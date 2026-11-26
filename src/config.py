"""Caminhos e configurações do projeto."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "dados"
PASTA_SAIDA = RAIZ / "dados_tratados"

CSV_SEP = ";"
CSV_ENCODING = "latin-1"

URL_IBGE_MUNICIPIOS = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"
URL_IBGE_SIDRA = "https://servicodados.ibge.gov.br/api/v3/agregados"
TIMEOUT = 30


def pasta_ano(ano: int) -> Path:
    """Pasta onde o INEP descompacta os microdados de um ano."""
    return PASTA_DADOS / f"microdados_enem_{ano}" / f"microdados_enem_{ano}"
