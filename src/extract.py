"""Extract: leitura dos CSVs brutos do INEP."""

from pathlib import Path

import pandas as pd

from src.config import CSV_ENCODING, CSV_SEP, PASTA_DADOS


def caminho_csv(ano: int, arquivo: str) -> Path:
    """Ex.: (2024, 'RESULTADOS') -> dados/microdados_enem_2024/.../DADOS/RESULTADOS_2024.csv"""
    pasta = PASTA_DADOS / f"microdados_enem_{ano}" / f"microdados_enem_{ano}" / "DADOS"
    return pasta / f"{arquivo}_{ano}.csv"


def extract(ano: int, arquivo: str, nrows: int | None = None) -> pd.DataFrame:
    """Lê o CSV bruto. Use nrows para ler só uma amostra."""
    caminho = caminho_csv(ano, arquivo)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    return pd.read_csv(caminho, sep=CSV_SEP, encoding=CSV_ENCODING, nrows=nrows, low_memory=False)
