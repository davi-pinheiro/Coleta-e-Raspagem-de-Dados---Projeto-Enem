"""Extract: dados dos municípios pelas APIs do IBGE.
Com população e PIB calculamos o PIB per capita. O código do município do
IBGE é o mesmo dos microdados (CO_MUNICIPIO_PROVA, CO_MUNICIPIO_ESC).
"""

import pandas as pd
import requests

from src.config import TIMEOUT, URL_IBGE_MUNICIPIOS, URL_IBGE_SIDRA

TABELA_POPULACAO, VARIAVEL_POPULACAO = 4709, 93
TABELA_PIB, VARIAVEL_PIB = 5938, 37
ANO_REFERENCIA = 2022 


def buscar_json(url: str) -> list | dict:
    resposta = requests.get(url, timeout=TIMEOUT)
    resposta.raise_for_status()
    return resposta.json()


def extract_localidades() -> pd.DataFrame:
    """Código, nome, UF e região de todos os municípios."""
    linhas = []
    for municipio in buscar_json(URL_IBGE_MUNICIPIOS):
        uf = municipio["regiao-imediata"]["regiao-intermediaria"]["UF"]
        linhas.append(
            {
                "CO_MUNICIPIO": municipio["id"],
                "NO_MUNICIPIO": municipio["nome"],
                "SG_UF": uf["sigla"],
                "NO_REGIAO": uf["regiao"]["nome"],
            }
        )
    return pd.DataFrame(linhas)


def extract_sidra(tabela: int, variavel: int, ano: int, nome_coluna: str) -> pd.DataFrame:
    """Busca uma variável do SIDRA para todos os municípios (nível N6)."""
    url = f"{URL_IBGE_SIDRA}/{tabela}/periodos/{ano}/variaveis/{variavel}?localidades=N6[all]"
    series = buscar_json(url)[0]["resultados"][0]["series"]
    df = pd.DataFrame(
        {
            "CO_MUNICIPIO": [int(s["localidade"]["id"]) for s in series],
            nome_coluna: [s["serie"][str(ano)] for s in series],
        }
    )
    df[nome_coluna] = pd.to_numeric(df[nome_coluna], errors="coerce")
    return df


def extract_municipios(ano: int = ANO_REFERENCIA) -> pd.DataFrame:
    """Uma linha por município: localização, população, PIB e PIB per capita (R$)."""
    populacao = extract_sidra(TABELA_POPULACAO, VARIAVEL_POPULACAO, ano, "POPULACAO")
    pib = extract_sidra(TABELA_PIB, VARIAVEL_PIB, ano, "PIB_MIL_REAIS")

    df = extract_localidades().merge(populacao, on="CO_MUNICIPIO", how="left")
    df = df.merge(pib, on="CO_MUNICIPIO", how="left")
    df["PIB_PER_CAPITA"] = df["PIB_MIL_REAIS"] * 1000 / df["POPULACAO"]
    df["ANO_REFERENCIA"] = ano
    return df
