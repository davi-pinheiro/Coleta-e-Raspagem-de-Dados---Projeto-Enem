"""Load: salva os dados transformados."""

from pathlib import Path

import pandas as pd

from src.config import PASTA_SAIDA


def load(df: pd.DataFrame, ano: int, arquivo: str) -> Path:
    """Salva o DataFrame em dados_tratados/<ARQUIVO>_<ANO>.parquet."""
    PASTA_SAIDA.mkdir(exist_ok=True)
    destino = PASTA_SAIDA / f"{arquivo}_{ano}.parquet"
    df.to_parquet(destino, index=False)
    return destino
