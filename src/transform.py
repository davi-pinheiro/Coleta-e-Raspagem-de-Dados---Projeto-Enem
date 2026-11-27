"""Transform: pré-processamento dos dados."""

import pandas as pd
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import RobustScaler, OneHotEncoder, LabelEncoder


class DataPreProcessing:
    def __init__(self, null_symbol, columns_types):
        self.null_symbol = null_symbol
        self.columns_types = columns_types
# Limpeza de Dados -------------------------------------------------------------
    def null_standardization(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.replace(self.null_symbol, np.nan)

    def remove_null_values(df:pd.DataFrame) -> pd.DataFrame:
        return df.dropna()
# ------------------------------------------------------------------------------
# Tipagem de Dados -------------------------------------------------------------
    def separator_standardization(df: pd.DataFrame) -> pd.DataFrame:
        return df.replace(",", ".")

    def convert_columns_types(self, df: pd.DataFrame) -> pd.DataFrame:
        count = 0
        for column in df.columns:
            df[column] = df[column].astype(self.columns_types[count])
            count += 1
        return df
# ------------------------------------------------------------------------------
# Codificação de Categóricos ---------------------------------------------------
    
# ------------------------------------------------------------------------------
    def transform(df: pd.DataFrame) -> pd.DataFrame:
        """Pré-processamento dos dados.

        TODO: implementar (limpeza, tratamento de nulos, tipos, filtros, etc.).
        Por enquanto retorna os dados sem alteração.
        """
        return df
