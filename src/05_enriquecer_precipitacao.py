"""
Passo 5: Cruzamento Geoespacial e Temporal para Enriquecimento com Dados de Precipitação (Chuva).
1. Mapeia os arquivos CSV das estações pelo cabeçalho interno.
2. Executa CROSS JOIN LATERAL no PostgreSQL para encontrar a estação mais próxima de cada acidente.
3. Sincroniza temporalmente arredondando o horário do acidente para hora cheia (dt.floor('h')).
4. Atualiza a coluna 'precipitacao' em lote na tabela 'prf_accidents' via tabela temporária.
"""
import glob
import os
import sys
from pathlib import Path
import psycopg2
from psycopg2.extras import execute_values
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent))
from config import INMET_CSV_DIR, DB_CONFIG


def mapear_arquivos_por_metadados() -> dict:
    """Lê o cabeçalho interno dos CSVs do INMET para indexar por nome de estação."""
    print("1/4. Mapeando arquivos CSV pelo conteúdo interno...")
    indice_arquivos = {}
    caminhos_csv = glob.glob(os.path.join(str(INMET_CSV_DIR), '*.csv'))

    for caminho in caminhos_csv:
        try:
            with open(caminho, 'r', encoding='latin-1') as f:
                for _ in range(15):
                    linha = f.readline().strip()
                    if not linha:
                        continue

                    if 'NOME' in linha.upper():
                        linha_limpa = linha.replace(';', ':')
                        partes = linha_limpa.split(':')
                        if len(partes) >= 2:
                            nome_cidade = partes[1].strip().upper()
                            indice_arquivos[nome_cidade] = caminho
                        break
        except Exception as e:
            print(f"  [ERRO] Falha ao ler cabeçalho de {caminho}: {e}")

    print(f"     Total de estações mapeadas: {len(indice_arquivos)}")
    return indice_arquivos


def obter_mapeamento_acidentes_cidades() -> pd.DataFrame:
    """Executa o cálculo de distância euclidiana mínima no PostgreSQL via LATERAL join."""
    print("2/4. Identificando a estação meteorológica mais próxima para cada acidente no PostgreSQL...")
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        query = """
            SELECT
                a.id AS acidente_id,
                a.data_inversa,
                a.horario,
                UPPER(c.nome) AS cidade_nome
            FROM prf_accidents a
            CROSS JOIN LATERAL (
                SELECT nome
                FROM inmet_cities c
                ORDER BY
                    POWER(CAST(REPLACE(NULLIF(TRIM(a.latitude), ''), ',', '.') AS REAL) - c.latitude, 2) +
                    POWER(CAST(REPLACE(NULLIF(TRIM(a.longitude), ''), ',', '.') AS REAL) - c.longitude, 2)
                LIMIT 1
            ) c
            WHERE a.latitude IS NOT NULL
              AND TRIM(a.latitude) != ''
              AND a.longitude IS NOT NULL
              AND TRIM(a.longitude) != '';
        """

        cursor.execute(query)
        colunas = [desc[0] for desc in cursor.description]
        dados = cursor.fetchall()

        cursor.close()
        conn.close()

        print(f"     Sucesso: {len(dados):,} acidentes com coordenadas mapeados para estações.")
        return pd.DataFrame(dados, columns=colunas)

    except Exception as e:
        print(f"  [ERRO] Falha na consulta espacial ao banco: {e}")
        return pd.DataFrame()


def carregar_dados_chuva_cidade(caminho_arquivo: str):
    """Carrega as medições horárias de precipitação pluviométrica de uma estação."""
    try:
        skip_idx = 8
        with open(caminho_arquivo, 'r', encoding='latin-1') as f:
            for i, line in enumerate(f):
                if 'DATA' in line.upper() and ';' in line:
                    skip_idx = i
                    break

        df_chuva = pd.read_csv(
            caminho_arquivo,
            sep=';',
            encoding='latin-1',
            skiprows=skip_idx,
            na_values=['null', '-9999', 'nan'],
            low_memory=False,
            decimal=','
        )
    except Exception as e:
        print(f"  [ERRO] Falha ao ler CSV '{caminho_arquivo}': {e}")
        return None

    df_chuva.columns = df_chuva.columns.str.strip().str.lower()

    try:
        col_data = [c for c in df_chuva.columns if 'data' in c][0]
        col_hora = [c for c in df_chuva.columns if 'hora' in c and 'precipita' not in c][0]
        col_precip = [c for c in df_chuva.columns if 'precipita' in c][0]
    except IndexError:
        return None

    # Formata hora (ex: '0' ou '1400' -> '00:00' e '14:00')
    df_chuva[col_hora] = df_chuva[col_hora].astype(str).str.zfill(4).str.replace(r'(\d{2})(\d{2})', r'\1:\2', regex=True)

    df_chuva['data_hora_padrao'] = pd.to_datetime(
        df_chuva[col_data].astype(str) + ' ' + df_chuva[col_hora],
        errors='coerce'
    )

    df_chuva[col_precip] = pd.to_numeric(
        df_chuva[col_precip].astype(str).str.replace(',', '.'),
        errors='coerce'
    ).fillna(0.0)

    df_chuva = df_chuva.dropna(subset=['data_hora_padrao'])
    return dict(zip(df_chuva['data_hora_padrao'], df_chuva[col_precip]))


def atualizar_banco_em_lote(dados_atualizacao: list):
    """Atualização em massa no PostgreSQL utilizando tabela temporária e execute_values."""
    if not dados_atualizacao:
        return
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Garante que a coluna 'precipitacao' exista na tabela
        cursor.execute("ALTER TABLE prf_accidents ADD COLUMN IF NOT EXISTS precipitacao REAL;")

        cursor.execute("""
            CREATE TEMP TABLE temp_precipitacao (
                acidente_id INT,
                valor_chuva REAL
            ) ON COMMIT DROP;
        """)

        query_insert_temp = "INSERT INTO temp_precipitacao (acidente_id, valor_chuva) VALUES %s"
        execute_values(cursor, query_insert_temp, dados_atualizacao, page_size=10000)

        cursor.execute("""
            UPDATE prf_accidents p
            SET precipitacao = t.valor_chuva
            FROM temp_precipitacao t
            WHERE p.id = t.acidente_id;
        """)

        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"  [ERRO] Falha na atualização massiva: {e}")


def main():
    print("=" * 70)
    print("INICIANDO ENRIQUECIMENTO DE PRECIPITAÇÃO PLUVIOMÉTRICA (INMET -> PRF)")
    print("=" * 70)

    indice_arquivos = mapear_arquivos_por_metadados()
    if not indice_arquivos:
        return

    df_acidentes = obter_mapeamento_acidentes_cidades()
    if df_acidentes.empty:
        return

    print("3/4. Realizando sincronização temporal horária...")
    df_acidentes['data_hora_padrao'] = pd.to_datetime(
        df_acidentes['data_inversa'].astype(str) + ' ' + df_acidentes['horario'].astype(str),
        errors='coerce'
    )
    # Arredondamento para hora cheia (alinhamento com medições horárias do INMET)
    df_acidentes['data_hora_padrao'] = df_acidentes['data_hora_padrao'].dt.floor('h')

    grupos_por_cidade = df_acidentes.groupby('cidade_nome')
    dados_para_atualizar = []

    for nome_cidade, registros in grupos_por_cidade:
        caminho_csv = indice_arquivos.get(nome_cidade)
        if not caminho_csv:
            continue

        mapa_chuva = carregar_dados_chuva_cidade(caminho_csv)
        if mapa_chuva is None:
            continue

        for _, linha in registros.iterrows():
            if pd.isna(linha['data_hora_padrao']):
                continue

            valor_chuva = mapa_chuva.get(linha['data_hora_padrao'], None)
            if pd.notna(valor_chuva):
                if isinstance(valor_chuva, str):
                    valor_chuva = float(valor_chuva.replace(',', '.'))
                dados_para_atualizar.append((int(linha['acidente_id']), float(valor_chuva)))

    print(f"4/4. Gravando {len(dados_para_atualizar):,} registros de precipitação no PostgreSQL...")
    if dados_para_atualizar:
        atualizar_banco_em_lote(dados_para_atualizar)
        print("\n[SUCESSO] Pipeline de enriquecimento climático concluído com sucesso!")
    else:
        print("\n[AVISO] Nenhum cruzamento temporal exato encontrado.")


if __name__ == '__main__':
    main()
