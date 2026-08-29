"""
Configurações Globais do Projeto: Caminhos de Diretórios e Conexão ao SGBD PostgreSQL.
Carrega configurações a partir do arquivo .env ou variáveis de ambiente do sistema.
"""
import os
from pathlib import Path

# --- Caminhos do Sistema de Arquivos ---
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

PRF_ZIP_DIR = DATA_DIR / "prf" / "zip"
PRF_CSV_DIR = DATA_DIR / "prf" / "csv"
INMET_CSV_DIR = DATA_DIR / "inmet" / "csv"


def carregar_env(caminho_env: Path):
    """Carregador nativo de variáveis do arquivo .env (dispensa dependências externas)."""
    if caminho_env.exists():
        with open(caminho_env, 'r', encoding='utf-8') as f:
            for linha in f:
                linha = linha.strip()
                if linha and not linha.startswith('#') and '=' in linha:
                    chave, valor = linha.split('=', 1)
                    os.environ.setdefault(chave.strip(), valor.strip().strip('"').strip("'"))


# Carrega o arquivo .env da raiz do projeto, se existir
carregar_env(BASE_DIR / ".env")

# --- Configurações de Conexão com o Banco de Dados PostgreSQL ---
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "database": os.getenv("DB_NAME", "prf-accidents-database"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres")
}

DB_URI = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
