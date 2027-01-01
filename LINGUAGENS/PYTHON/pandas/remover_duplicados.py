"""Instale a biblioteca com python -m pip install pandas."""
from pathlib import Path

import pandas as pd

cores = pd.read_csv(Path(__file__).with_name("cores.csv"))
print("Linhas repetidas:", cores.duplicated().sum())
# Por padrão, drop_duplicates mantém a primeira ocorrência de cada linha.
print(cores.drop_duplicates().to_string(index=False))
