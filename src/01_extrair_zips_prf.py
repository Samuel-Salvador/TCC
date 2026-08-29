"""
Passo 1: Descompactação automatizada dos arquivos ZIP da PRF (2007 a 2026).
Extrai apenas os arquivos .csv que iniciam com o prefixo 'datatran' diretamente para 'data/prf/csv'.
"""
import zipfile
import shutil
from pathlib import Path
import sys

# Garante a importação do módulo de configurações
sys.path.append(str(Path(__file__).resolve().parent))
from config import PRF_ZIP_DIR, PRF_CSV_DIR


def extrair_csv_de_zips(pasta_origem: Path, pasta_destino: Path, prefixo: str = "datatran"):
    pasta_origem = Path(pasta_origem)
    pasta_destino = Path(pasta_destino)
    pasta_destino.mkdir(parents=True, exist_ok=True)

    if not pasta_origem.exists() or not pasta_origem.is_dir():
        print(f"Erro: O diretório de origem '{pasta_origem}' não existe.")
        return

    arquivos_zip = sorted(list(pasta_origem.glob("*.zip")))
    if not arquivos_zip:
        print(f"Nenhum arquivo .zip foi encontrado em '{pasta_origem}'.")
        return

    print(f"Encontrados {len(arquivos_zip)} arquivo(s) .zip em '{pasta_origem}'. Iniciando a extração...\n")
    total_extraidos = 0

    for caminho_zip in arquivos_zip:
        try:
            with zipfile.ZipFile(caminho_zip, 'r') as zf:
                itens = zf.namelist()
                alvos = [
                    item for item in itens
                    if Path(item).name.startswith(prefixo) and item.lower().endswith('.csv')
                ]

                if not alvos:
                    continue

                for alvo in alvos:
                    nome_destino = Path(alvo).name
                    caminho_final = pasta_destino / nome_destino

                    with zf.open(alvo) as fonte, open(caminho_final, 'wb') as dest:
                        shutil.copyfileobj(fonte, dest)

                    print(f"  [EXTRAÍDO] {nome_destino} (Origem: {caminho_zip.name})")
                    total_extraidos += 1

        except zipfile.BadZipFile:
            print(f"  [AVISO] Arquivo '{caminho_zip.name}' corrompido ou formato zip inválido.")
        except Exception as e:
            print(f"  [ERRO] Falha ao processar '{caminho_zip.name}': {e}")

    print(f"\n[SUCESSO] Processo concluído! Total de {total_extraidos} arquivo(s) .csv extraído(s) em '{pasta_destino}'.")


if __name__ == "__main__":
    extrair_csv_de_zips(PRF_ZIP_DIR, PRF_CSV_DIR)
