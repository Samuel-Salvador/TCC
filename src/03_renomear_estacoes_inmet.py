"""
Passo 3: Padronização e higienização dos nomes dos arquivos CSV das estações do INMET.
Lê o cabeçalho interno de cada arquivo em 'data/inmet/csv' e o renomeia para '{NOME_ESTACAO}.csv'.
"""
import os
import csv
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from config import INMET_CSV_DIR


def renomear_arquivos_estacoes(diretorio: Path):
    diretorio = Path(diretorio)
    if not diretorio.exists():
        print(f"Erro: Diretório '{diretorio}' não existe.")
        return

    arquivos = [f for f in os.listdir(diretorio) if f.lower().endswith('.csv')]
    print(f"Encontrados {len(arquivos)} arquivo(s) em '{diretorio}'. Iniciando renomeação...\n")

    renomeados = 0
    ignorados = 0

    for nome_arquivo in arquivos:
        caminho_antigo = diretorio / nome_arquivo
        nome_cidade = None

        try:
            with open(caminho_antigo, 'r', encoding='latin-1') as arquivo:
                leitor_csv = csv.reader(arquivo)
                primeira_linha = next(leitor_csv, None)

                if primeira_linha and len(primeira_linha) > 0:
                    celula_a1 = primeira_linha[0].strip()
                    if celula_a1.lower().startswith("nome:"):
                        nome_cidade = celula_a1.split(":", 1)[1].strip()

            if nome_cidade:
                # Remove caracteres inválidos para sistemas de arquivos
                for char in '<>:"/\\|?*':
                    nome_cidade = nome_cidade.replace(char, '')

                novo_nome_arquivo = f"{nome_cidade}.csv"
                caminho_novo = diretorio / novo_nome_arquivo

                if caminho_antigo != caminho_novo:
                    if not caminho_novo.exists():
                        os.rename(caminho_antigo, caminho_novo)
                        renomeados += 1
                        print(f"  [RENOMEADO] '{nome_arquivo}' -> '{novo_nome_arquivo}'")
                    else:
                        ignorados += 1
                        print(f"  [AVISO] '{novo_nome_arquivo}' já existe. Arquivo '{nome_arquivo}' mantido.")
                else:
                    ignorados += 1
            else:
                ignorados += 1
                print(f"  [IGNORADO] '{nome_arquivo}' não contém padrão de cabeçalho 'Nome:'.")

        except Exception as e:
            print(f"  [ERRO] Falha ao processar '{nome_arquivo}': {e}")

    print(f"\n[SUCESSO] Concluído! Renomeados: {renomeados} | Mantidos/Ignorados: {ignorados}")


if __name__ == "__main__":
    renomear_arquivos_estacoes(INMET_CSV_DIR)
