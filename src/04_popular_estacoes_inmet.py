"""
Passo 4: Criação e população da tabela 'inmet_cities' no PostgreSQL.
Extrai as coordenadas geográficas (latitude, longitude, altitude) dos metadados dos CSVs do INMET
e cadastra todas as estações meteorológicas com chave primária autoincremental (SERIAL).
"""
import glob
import os
import sys
from pathlib import Path
import psycopg2

sys.path.append(str(Path(__file__).resolve().parent))
from config import INMET_CSV_DIR, DB_CONFIG


def extrair_metadados_inmet(caminho_arquivo: str) -> dict:
    dados = {}
    with open(caminho_arquivo, 'r', encoding='latin-1') as f:
        for _ in range(10):
            linha = f.readline().strip()
            if not linha:
                continue

            linha_limpa = linha.replace(';', ':')
            partes = linha_limpa.split(':')

            if len(partes) >= 2:
                chave = partes[0].strip().lower()
                valor = partes[1].strip()

                if 'nome' in chave:
                    dados['nome'] = valor
                elif 'latitude' in chave:
                    try:
                        dados['latitude'] = float(valor.replace(',', '.'))
                    except ValueError:
                        pass
                elif 'longitude' in chave:
                    try:
                        dados['longitude'] = float(valor.replace(',', '.'))
                    except ValueError:
                        pass
                elif 'altitude' in chave:
                    try:
                        dados['altitude'] = float(valor.replace(',', '.'))
                    except ValueError:
                        pass

    return dados


def popular_tabela_estacoes(lista_estacoes: list):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Criação da tabela relacional de estações
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inmet_cities (
                id SERIAL PRIMARY KEY,
                nome VARCHAR(255),
                latitude REAL,
                longitude REAL,
                altitude REAL
            );
        ''')

        query_insert = '''
            INSERT INTO inmet_cities (nome, latitude, longitude, altitude)
            VALUES (%s, %s, %s, %s);
        '''

        contador = 0
        for estacao in lista_estacoes:
            if 'nome' in estacao and 'latitude' in estacao and 'longitude' in estacao:
                cursor.execute(query_insert, (
                    estacao.get('nome'),
                    estacao.get('latitude'),
                    estacao.get('longitude'),
                    estacao.get('altitude')
                ))
                contador += 1

        conn.commit()
        print(f"[SUCESSO] {contador} estações inseridas com sucesso na tabela 'inmet_cities'.")

    except Exception as e:
        print(f"[ERRO] Falha no banco de dados: {e}")
        if 'conn' in locals() and conn:
            conn.rollback()
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()


def main():
    padrao = os.path.join(str(INMET_CSV_DIR), '*.csv')
    caminhos_csv = sorted(glob.glob(padrao))
    print(f"Encontrados {len(caminhos_csv)} arquivos meteorológicos em '{INMET_CSV_DIR}'. Extraindo metadados...")

    dados_extraidos = []
    for caminho in caminhos_csv:
        try:
            dados = extrair_metadados_inmet(caminho)
            if dados:
                dados_extraidos.append(dados)
        except Exception as e:
            print(f"  [ERRO] Falha no arquivo '{caminho}': {e}")

    if dados_extraidos:
        popular_tabela_estacoes(dados_extraidos)
    else:
        print("Nenhum metadado válido foi extraído.")


if __name__ == '__main__':
    main()
