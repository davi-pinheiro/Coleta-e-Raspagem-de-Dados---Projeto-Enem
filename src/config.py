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
    """Pasta dos microdados do ano (com ou sem a subpasta repetida)."""
    pasta = PASTA_DADOS / f"microdados_enem_{ano}"
    aninhada = pasta / f"microdados_enem_{ano}"
    return aninhada if aninhada.exists() else pasta
