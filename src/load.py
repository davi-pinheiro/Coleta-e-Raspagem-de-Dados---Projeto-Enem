"""Load: salva os dados transformados."""

from pathlib import Path

import pandas as pd

from src.config import PASTA_SAIDA


def load(df: pd.DataFrame, nome: str) -> Path:
    """Salva o DataFrame em dados_tratados/<nome>.parquet."""
    PASTA_SAIDA.mkdir(exist_ok=True)
    destino = PASTA_SAIDA / f"{nome}.parquet"
    df.to_parquet(destino, index=False)
    return destino
