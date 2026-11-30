"""Transform: limpeza dos microdados do ENEM.

Filtra presentes sem treineiros, troca códigos por rótulos, ajusta tipos e cria NOTA_MEDIA.
Rótulos: dicionário oficial do INEP.
"""

import pandas as pd

AREAS = ["CN", "CH", "LC", "MT"]
PRESENCAS = [f"TP_PRESENCA_{a}" for a in AREAS]
NOTAS = [f"NU_NOTA_{a}" for a in AREAS] + ["NU_NOTA_REDACAO"]
PRESENTE = 1

# Colunas usadas (o CSV tem 76)
COLUNAS = [
    "NU_INSCRICAO", "NU_ANO", "TP_FAIXA_ETARIA", "TP_SEXO", "TP_COR_RACA",
    "TP_ST_CONCLUSAO", "TP_ESCOLA", "IN_TREINEIRO", "TP_DEPENDENCIA_ADM_ESC",
    "TP_LOCALIZACAO_ESC", "CO_MUNICIPIO_PROVA", "NO_MUNICIPIO_PROVA", "SG_UF_PROVA",
    *PRESENCAS, "TP_LINGUA", "TP_STATUS_REDACAO", *NOTAS, "Q006",
]

ROTULOS = {
    "TP_SEXO": {"F": "Feminino", "M": "Masculino"},
    "TP_COR_RACA": {
        0: "Não declarado", 1: "Branca", 2: "Preta", 3: "Parda", 4: "Amarela",
        5: "Indígena", 6: "Não dispõe da informação",
    },
    "TP_ESCOLA": {1: "Não respondeu", 2: "Pública", 3: "Privada"},
    "TP_DEPENDENCIA_ADM_ESC": {1: "Federal", 2: "Estadual", 3: "Municipal", 4: "Privada"},
    "TP_LOCALIZACAO_ESC": {1: "Urbana", 2: "Rural"},
    "TP_LINGUA": {0: "Inglês", 1: "Espanhol"},
    "TP_ST_CONCLUSAO": {
        1: "Já concluiu", 2: "Conclui no ano da prova", 3: "Conclui depois", 4: "Não concluiu",
    },
}

FAIXA_ETARIA = {
    1: "Menor de 17", 2: "17", 3: "18", 4: "19", 5: "20", 6: "21", 7: "22", 8: "23",
    9: "24", 10: "25", 11: "26 a 30", 12: "31 a 35", 13: "36 a 40", 14: "41 a 45",
    15: "46 a 50", 16: "51 a 55", 17: "56 a 60", 18: "61 a 65", 19: "66 a 70", 20: "Maior de 70",
}

# Q006 = renda da família, em salários mínimos (SM) para comparar anos
RENDA_FAMILIAR = {
    "A": "Nenhuma renda", "B": "Até 1 SM", "C": "1 a 1,5 SM", "D": "1,5 a 2 SM",
    "E": "2 a 2,5 SM", "F": "2,5 a 3 SM", "G": "3 a 4 SM", "H": "4 a 5 SM",
    "I": "5 a 6 SM", "J": "6 a 7 SM", "K": "7 a 8 SM", "L": "8 a 9 SM",
    "M": "9 a 10 SM", "N": "10 a 12 SM", "O": "12 a 15 SM", "P": "15 a 20 SM",
    "Q": "Mais de 20 SM",
}


def filtrar_participantes(df: pd.DataFrame) -> pd.DataFrame:
    """Presentes nas 4 provas, com as 5 notas, sem treineiros."""
    presentes = (df[PRESENCAS] == PRESENTE).all(axis=1)
    com_notas = df[NOTAS].notna().all(axis=1)
    nao_treineiro = df["IN_TREINEIRO"] == 0
    return df[presentes & com_notas & nao_treineiro]


def rotular(df: pd.DataFrame) -> pd.DataFrame:
    """Códigos -> rótulos (idade e renda ordenadas)."""
    categorias = {
        coluna: pd.Categorical(df[coluna].map(mapa), categories=list(dict.fromkeys(mapa.values())))
        for coluna, mapa in ROTULOS.items()
    }
    categorias["FAIXA_ETARIA"] = pd.Categorical(
        df["TP_FAIXA_ETARIA"].map(FAIXA_ETARIA),
        categories=list(FAIXA_ETARIA.values()),
        ordered=True,
    )
    categorias["RENDA_FAMILIAR"] = pd.Categorical(
        df["Q006"].map(RENDA_FAMILIAR),
        categories=list(RENDA_FAMILIAR.values()),
        ordered=True,
    )
    return df.assign(**categorias).drop(columns=["TP_FAIXA_ETARIA", "Q006"])


def ajustar_tipos(df: pd.DataFrame) -> pd.DataFrame:
    """Notas float32, códigos inteiros."""
    return df.astype(
        {
            **{nota: "float32" for nota in NOTAS},
            "NU_INSCRICAO": "int64",
            "NU_ANO": "int16",
            "CO_MUNICIPIO_PROVA": "int32",
            "TP_STATUS_REDACAO": "int8",
        }
    )


def transform_microdados(df: pd.DataFrame) -> pd.DataFrame:
    """Limpa um pedaço do MICRODADOS_ENEM."""
    limpo = ajustar_tipos(rotular(filtrar_participantes(df)))
    limpo = limpo.drop(columns=[*PRESENCAS, "IN_TREINEIRO"])
    return limpo.assign(NOTA_MEDIA=limpo[NOTAS].mean(axis=1).astype("float32"))


def finalizar_microdados(partes: list[pd.DataFrame]) -> pd.DataFrame:
    """Junta pedaços, tira duplicados e confere notas entre 0 e 1000."""
    df = pd.concat(partes, ignore_index=True).drop_duplicates("NU_INSCRICAO")
    df = df.astype({"NO_MUNICIPIO_PROVA": "category", "SG_UF_PROVA": "category"})

    fora_da_escala = ~df[NOTAS].apply(lambda nota: nota.between(0, 1000)).all(axis=1)
    if fora_da_escala.any():
        raise ValueError(f"{fora_da_escala.sum()} participantes com nota fora de 0 a 1000")
    return df.reset_index(drop=True)


def agregar_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    """Médias por município da prova. % escola pública: só quem informou a escola."""
    informou_escola = df["TP_ESCOLA"].isin(["Pública", "Privada"])
    base = df.assign(
        ESCOLA_PUBLICA=(df["TP_ESCOLA"] == "Pública").where(informou_escola).astype("float32")
    )
    medias = {f"MEDIA_{nota.removeprefix('NU_NOTA_')}": (nota, "mean") for nota in NOTAS}
    agrupado = base.groupby("CO_MUNICIPIO_PROVA").agg(
        N_PARTICIPANTES=("NU_INSCRICAO", "size"),
        **medias,
        NOTA_MEDIA=("NOTA_MEDIA", "mean"),
        PCT_ESCOLA_PUBLICA=("ESCOLA_PUBLICA", "mean"),
    )
    medias_float = agrupado.drop(columns="N_PARTICIPANTES").astype("float64")
    agrupado = agrupado[["N_PARTICIPANTES"]].join(
        medias_float.assign(PCT_ESCOLA_PUBLICA=medias_float["PCT_ESCOLA_PUBLICA"] * 100).round(2)
    )
    return agrupado.rename_axis("CO_MUNICIPIO").reset_index()
