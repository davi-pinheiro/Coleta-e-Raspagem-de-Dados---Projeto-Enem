"""Executa o pipeline ETL do projeto ENEM.

Uso:
    py main.py csv 2024 RESULTADOS --nrows 100000   # microdados (CSV)
    py main.py ibge                                 # municípios: população e PIB (API do IBGE)
"""

import argparse

import pandas as pd

from src.extract.api_ibge import extract_municipios
from src.extract.microdados import extract_csv
from src.load import load
from src.transform import transform


def rodar(df: pd.DataFrame, nome: str) -> None:
    """Transform + load, mostrando o tamanho em cada etapa."""
    print(f"Extract: {len(df):,} linhas, {df.shape[1]} colunas")
    df = transform(df)
    print(f"Transform: {len(df):,} linhas")
    print(f"Load: salvo em {load(df, nome)}")


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="ETL dos dados do ENEM")
    fontes = parser.add_subparsers(dest="fonte", required=True)

    csv = fontes.add_parser("csv", help="Microdados do INEP (CSV)")
    csv.add_argument("ano", type=int, help="Ano da prova (ex.: 2024)")
    csv.add_argument(
        "arquivo",
        help="Nome do arquivo sem o ano (ex.: MICRODADOS_ENEM, PARTICIPANTES, RESULTADOS, ITENS_PROVA)",
    )
    csv.add_argument("--nrows", type=int, default=None, help="Ler só N linhas (útil para testes)")

    fontes.add_parser("ibge", help="Municípios: população, PIB e PIB per capita (API do IBGE)")
    return parser


def main() -> None:
    args = criar_parser().parse_args()

    if args.fonte == "csv":
        rodar(extract_csv(args.ano, args.arquivo, args.nrows), f"{args.arquivo}_{args.ano}")
    elif args.fonte == "ibge":
        rodar(extract_municipios(), "MUNICIPIOS_IBGE")


if __name__ == "__main__":
    main()
