"""Transform: limpeza dos municípios do IBGE e junção com as notas."""

import pandas as pd

TOTAL_MUNICIPIOS_MINIMO = 5500
# Municípios ordenados por PIB per capita e divididos em 5 faixas de 20%
FAIXAS_PIB = [
    "1-20% (mais pobres)", "21-40%", "41-60%", "61-80%", "81-100% (mais ricos)",
]
PORTES = {
    "Até 20 mil hab.": 20_000,
    "20 a 100 mil": 100_000,
    "100 a 500 mil": 500_000,
    "Mais de 500 mil": float("inf"),
}
SETORES = {
    "VA_AGROPECUARIA": "Agropecuária",
    "VA_INDUSTRIA": "Indústria",
    "VA_SERVICOS": "Serviços",
    "VA_ADM_PUBLICA": "Administração pública",
}


def porte(populacao: pd.Series) -> pd.Categorical:
    """Faixa de tamanho do município pela população."""
    return pd.cut(populacao, bins=[0, *PORTES.values()], labels=list(PORTES))


def participacao_setores(df: pd.DataFrame) -> pd.DataFrame:
    """% de cada setor no valor adicionado e setor que mais pesa."""
    pct = {
        f"PCT_{coluna.removeprefix('VA_')}": (df[coluna] / df["VA_TOTAL"] * 100).round(1)
        for coluna in SETORES
    }
    predominante = df[list(SETORES)].idxmax(axis=1).map(SETORES)
    return pd.DataFrame(pct).assign(
        SETOR_PREDOMINANTE=pd.Categorical(predominante, categories=list(SETORES.values()))
    )


def transform_ibge(df: pd.DataFrame) -> pd.DataFrame:
    """Tira municípios sem dados, ajusta tipos, cria faixas (riqueza, porte) e % por setor."""
    limpo = df.dropna(subset=["POPULACAO", "PIB_MIL_REAIS", "VA_TOTAL"])
    limpo = limpo.assign(
        NO_MUNICIPIO=limpo["NO_MUNICIPIO"].str.strip(),
        CO_MUNICIPIO=limpo["CO_MUNICIPIO"].astype("int32"),
        POPULACAO=limpo["POPULACAO"].astype("int64"),
        SG_UF=limpo["SG_UF"].astype("category"),
        NO_REGIAO=limpo["NO_REGIAO"].astype("category"),
        PIB_PER_CAPITA=limpo["PIB_PER_CAPITA"].round(2),
        FAIXA_PIB_PER_CAPITA=pd.qcut(limpo["PIB_PER_CAPITA"], q=5, labels=FAIXAS_PIB),
        PORTE=porte(limpo["POPULACAO"]),
    )
    limpo = pd.concat([limpo, participacao_setores(limpo)], axis=1)
    return validar_ibge(limpo).reset_index(drop=True)


def validar_ibge(df: pd.DataFrame) -> pd.DataFrame:
    """Confere cobertura, códigos, duplicados e valores positivos."""
    problemas = []
    if len(df) < TOTAL_MUNICIPIOS_MINIMO:
        problemas.append(f"só {len(df)} municípios")
    if df["CO_MUNICIPIO"].duplicated().any():
        problemas.append("códigos de município duplicados")
    if not df["CO_MUNICIPIO"].between(1_000_000, 9_999_999).all():
        problemas.append("código de município sem 7 dígitos")
    if not (df[["POPULACAO", "PIB_MIL_REAIS"]] > 0).all().all():
        problemas.append("população ou PIB não positivos")
    if problemas:
        raise ValueError("Dados do IBGE inválidos: " + "; ".join(problemas))
    return df


def juntar_municipios(notas: pd.DataFrame, ibge: pd.DataFrame) -> pd.DataFrame:
    """Notas + IBGE pelo código do município (só quem tem local de prova)."""
    return notas.merge(ibge, on="CO_MUNICIPIO", how="inner", validate="one_to_one")
