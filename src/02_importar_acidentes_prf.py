"""
Passo 2: Normalização de esquema e carga dos acidentes da PRF (2007-2026) no PostgreSQL.
Lê todos os CSVs da pasta 'data/prf/csv', compatibiliza dinamicamente colunas de esquemas recentes
(latitude, longitude, regional, delegacia, uop) e insere na tabela 'prf_accidents'.
"""
import glob
import os
import sys
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

sys.path.append(str(Path(__file__).resolve().parent))
from config import PRF_CSV_DIR, DB_URI

COLUNAS_ANOS_RECENTES = ['latitude', 'longitude', 'regional', 'delegacia', 'uop']


def importar_acidentes_prf():
    engine = create_engine(DB_URI)
    pasta_csv = str(PRF_CSV_DIR)

    arquivos_csv = sorted(glob.glob(os.path.join(pasta_csv, '*.csv')))

    if not arquivos_csv:
        print(f"Nenhum arquivo CSV encontrado na pasta '{pasta_csv}'.")
        return

    print(f"Encontrados {len(arquivos_csv)} arquivo(s) CSV. Iniciando importação para o PostgreSQL...\n")

    total_registros = 0
    for arquivo in arquivos_csv:
        nome_arquivo = os.path.basename(arquivo)
        print(f"  -> Lendo arquivo: {nome_arquivo}...")

        # Leitura com tipagem protegida e codificação padrão dos dados abertos federais
        df = pd.read_csv(arquivo, sep=';', encoding='latin1', low_memory=False)

        # Compatibilização dinâmica de evolução de esquema
        for col in COLUNAS_ANOS_RECENTES:
            if col not in df.columns:
                df[col] = None

        qtd_linhas = len(df)
        total_registros += qtd_linhas
        print(f"     Inserindo {qtd_linhas:,} linhas na tabela 'prf_accidents'...")

        # Inserção incremental
        df.to_sql('prf_accidents', engine, if_exists='append', index=False)

    print(f"\n[SUCESSO] Importação concluída! Total de {total_registros:,} registros processados.")


if __name__ == "__main__":
    importar_acidentes_prf()
