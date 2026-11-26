"""Extract: leitura dos CSVs dos microdados do INEP."""

from pathlib import Path

import pandas as pd

from src.config import CSV_ENCODING, CSV_SEP, pasta_ano


def caminho_csv(ano: int, arquivo: str) -> Path:
    """Ex.: (2024, 'RESULTADOS') -> dados/microdados_enem_2024/.../DADOS/RESULTADOS_2024.csv"""
    return pasta_ano(ano) / "DADOS" / f"{arquivo}_{ano}.csv"


def extract_csv(ano: int, arquivo: str, nrows: int | None = None, **kwargs) -> pd.DataFrame:
    """Lê o CSV bruto. Use nrows para ler só uma amostra.

    kwargs extras vão direto para pd.read_csv (ex.: usecols, chunksize).
    """
    caminho = caminho_csv(ano, arquivo)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    return pd.read_csv(
        caminho, sep=CSV_SEP, encoding=CSV_ENCODING, nrows=nrows, low_memory=False, **kwargs
    )
