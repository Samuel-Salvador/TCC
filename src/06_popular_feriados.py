"""
Passo 6: Criação e população da tabela permanente 'feriados_nacionais' no PostgreSQL.
Utiliza a biblioteca 'holidays' (holidays.Brazil) para obter os feriados oficiais
entre 2007 e 2026, calculando os feriados com potencial de fim de semana prolongado
(e_prolongado = TRUE) para capturar picos atípicos de fluxo rodoviário.
"""
import sys
from datetime import date
from pathlib import Path
import holidays
import psycopg2

sys.path.append(str(Path(__file__).resolve().parent))
from config import DB_CONFIG

DIAS_SEMANA_PT = {
    0: 'Segunda-feira',
    1: 'Terça-feira',
    2: 'Quarta-feira',
    3: 'Quinta-feira',
    4: 'Sexta-feira',
    5: 'Sábado',
    6: 'Domingo'
}


def obter_feriados_brasil(ano_inicio: int = 2007, ano_fim: int = 2026) -> list:
    """Gera a lista de feriados nacionais utilizando a biblioteca holidays."""
    br_holidays = holidays.Brazil(years=range(ano_inicio, ano_fim + 1), language='pt_BR')
    lista_feriados = []

    for dt, nome in sorted(br_holidays.items()):
        weekday = dt.weekday()
        dia_semana = DIAS_SEMANA_PT[weekday]

        # Lógica de Feriado Prolongado:
        # Feriados que caem em Segunda (0), Terça (1), Quinta (3) ou Sexta (4)
        # geram emendas e viagens de longa distância nas rodovias federais.
        e_prolongado = weekday in (0, 1, 3, 4)

        lista_feriados.append({
            "data": dt,
            "nome": nome,
            "tipo": "Nacional",
            "e_prolongado": e_prolongado,
            "dia_semana": dia_semana
        })

    return lista_feriados


def popular_tabela_feriados():
    feriados = obter_feriados_brasil(2007, 2026)

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Criação da tabela relacional no PostgreSQL
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feriados_nacionais (
                data DATE PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                tipo VARCHAR(50) DEFAULT 'Nacional',
                e_prolongado BOOLEAN DEFAULT FALSE,
                dia_semana VARCHAR(20)
            );
        ''')

        query_insert = '''
            INSERT INTO feriados_nacionais (data, nome, tipo, e_prolongado, dia_semana)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (data) DO UPDATE 
            SET nome = EXCLUDED.nome,
                tipo = EXCLUDED.tipo,
                e_prolongado = EXCLUDED.e_prolongado,
                dia_semana = EXCLUDED.dia_semana;
        '''

        for f in feriados:
            cursor.execute(query_insert, (
                f['data'],
                f['nome'],
                f['tipo'],
                f['e_prolongado'],
                f['dia_semana']
            ))

        conn.commit()
        print(f"[SUCESSO] {len(feriados)} feriados nacionais (2007-2026) carregados na tabela 'feriados_nacionais'.")

    except Exception as e:
        print(f"[ERRO] Falha ao popular feriados: {e}")
        if 'conn' in locals() and conn:
            conn.rollback()
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()


if __name__ == '__main__':
    popular_tabela_feriados()
