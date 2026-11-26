"""Executa o pipeline ETL dos microdados do ENEM.

Uso:
    py main.py 2024 RESULTADOS --nrows 100000
"""

import argparse

from src.extract import extract
from src.load import load
from src.transform import transform


def main() -> None:
    parser = argparse.ArgumentParser(description="ETL dos microdados do ENEM")
    parser.add_argument("ano", type=int, help="Ano da prova (ex.: 2024)")
    parser.add_argument(
        "arquivo",
        help="Nome do arquivo sem o ano (ex.: MICRODADOS_ENEM, PARTICIPANTES, RESULTADOS, ITENS_PROVA)",
    )
    parser.add_argument("--nrows", type=int, default=None, help="Ler só N linhas (útil para testes)")
    args = parser.parse_args()

    df = extract(args.ano, args.arquivo, args.nrows)
    print(f"Extract: {len(df):,} linhas, {df.shape[1]} colunas")

    df = transform(df)
    print(f"Transform: {len(df):,} linhas")

    destino = load(df, args.ano, args.arquivo)
    print(f"Load: salvo em {destino}")


if __name__ == "__main__":
    main()
