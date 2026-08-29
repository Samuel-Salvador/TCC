"""
Módulo de Extração de Séries Temporais Discretizadas com Preenchimento de Zeros (Zero-Filling).
Implementa a consulta canônica parametrizada por rodovia, UF, km_inicio e bin_size (5km, 20km, 50km),
já enriquecida com as variáveis exógenas de chuva (INMET) e feriados nacionais.
"""
import sys
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

sys.path.append(str(Path(__file__).resolve().parent))
from config import DB_URI

engine = create_engine(DB_URI)


def carregar_serie_trecho(
    rodovia: str,
    uf: str,
    km_inicio: float,
    bin_size_km: float,
    data_inicio: str = '2020-01-01',
    data_fim: str = '2024-12-31'
) -> pd.DataFrame:
    """
    Extrai a série temporal diária contínua para um trecho rodoviário específico (BR, UF, km_inicio a km_fim).
    
    Parâmetros:
    -----------
    rodovia : str
        Código numérico ou identificador da rodovia (ex.: '101', '116', '277', '381').
    uf : str
        Sigla da Unidade Federativa (ex.: 'PR', 'SC', 'MG', 'SP', 'RJ').
    km_inicio : float
        Ponto quilométrico inicial do trecho (ex.: 0.0, 20.0, 100.0).
    bin_size_km : float
        Resolução espacial do binning em quilômetros (ex.: 5.0, 20.0, 50.0).
    data_inicio : str
        Data de início da janela temporal (padrão experimental: '2020-01-01').
    data_fim : str
        Data de término da janela temporal (padrão experimental: '2024-12-31').

    Retorno:
    --------
    pd.DataFrame:
        DataFrame indexado por data diária (freq='D') contendo:
        - y_acidentes: contagem diária de acidentes no trecho (com zero-filling).
        - x_chuva: precipitação média diária no trecho (mm).
        - x_feriado: flag indicando se a data é feriado (0 ou 1).
        - x_feriado_prolongado: flag indicando se é feriado prolongado / pico de tráfego (0 ou 1).
    """
    km_fim = km_inicio + bin_size_km

    query = f"""
    WITH grade_temporal AS (
        -- 1. Gera todos os dias consecutivos do período de estudo (sem lacunas)
        SELECT generate_series(
            '{data_inicio}'::date, 
            '{data_fim}'::date, 
            '1 day'::interval
        )::date AS data_referencia
    ),
    acidentes_no_trecho AS (
        -- 2. Filtra a rodovia, estado e o intervalo quilométrico específico
        SELECT 
            data_inversa::date AS data_evento,
            COUNT(id) AS contagem_acidentes,
            AVG(COALESCE(precipitacao, 0.0)) AS precipitacao_media
        FROM prf_accidents
        WHERE br = '{rodovia}'
          AND uf = '{uf}'
          AND km IS NOT NULL 
          AND TRIM(km) != ''
          AND CAST(REPLACE(NULLIF(TRIM(km), ''), ',', '.') AS REAL) >= {km_inicio}
          AND CAST(REPLACE(NULLIF(TRIM(km), ''), ',', '.') AS REAL) <  {km_fim}
        GROUP BY data_inversa::date
    )
    -- 3. Junção completa: Série Temporal + Zero-Fill + Variáveis Exógenas (Chuva + Feriados)
    SELECT 
        gt.data_referencia AS data,
        COALESCE(act.contagem_acidentes, 0) AS y_acidentes,
        COALESCE(act.precipitacao_media, 0.0) AS x_chuva,
        CASE WHEN f.data IS NOT NULL THEN 1 ELSE 0 END AS x_feriado,
        CASE WHEN f.e_prolongado IS TRUE THEN 1 ELSE 0 END AS x_feriado_prolongado
    FROM grade_temporal gt
    LEFT JOIN acidentes_no_trecho act ON gt.data_referencia = act.data_evento
    LEFT JOIN feriados_nacionais f   ON gt.data_referencia = f.data
    ORDER BY gt.data_referencia ASC;
    """

    df = pd.read_sql(query, engine, parse_dates=['data'], index_col='data')
    df.index.freq = 'D'
    return df


if __name__ == "__main__":
    # Exemplo de teste rápido com trecho crítico da BR-277 no Paraná
    print("Testando extração para BR-277/PR (km 0 a 20)...")
    try:
        df_teste = carregar_serie_trecho(rodovia='277', uf='PR', km_inicio=0.0, bin_size_km=20.0)
        print(f"Sucesso! Série extraída com {len(df_teste)} dias.")
        print(f"Total de acidentes no período: {df_teste['y_acidentes'].sum()}")
        print(f"Esparsidade (% zeros): {(df_teste['y_acidentes'] == 0).mean() * 100:.2f}%")
        print("\nPrimeiras 5 linhas:")
        print(df_teste.head())
    except Exception as e:
        print(f"Erro ao extrair série (verifique se o PostgreSQL está ativo): {e}")
