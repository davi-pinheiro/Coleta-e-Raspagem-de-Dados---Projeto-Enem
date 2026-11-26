"""Caminhos e configurações do projeto."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "dados"
PASTA_SAIDA = RAIZ / "dados_tratados"

CSV_SEP = ";"
CSV_ENCODING = "latin-1"
