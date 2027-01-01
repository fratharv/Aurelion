
import pandas as pd
import numpy as np

from pathlib import Path


# STEP 1: Locate feature data

project_folder = Path(__file__).resolve().parent.parent

file_path = project_folder / "outputs" / "feature_data.csv"

data = pd.read_csv(file_path)


# STEP 2: Check required columns

required_columns = [
    "Daily_Return",
    "MA_5",
    "MA_10",
    "Volatility_5",
    "Momentum_5",
    "Volume_Change"
]
missing_columns = [
    col for col in required_columns
    if col not in data.columns
]

if missing_columns:
    raise ValueError(
        f"Missing feature columns: {missing_columns}"
    )

print("\nCHECKING FEATURE COLUMNS")

for column in required_columns:
    print(column, "FOUND")

print("\nDATASET INFORMATION")

print("Total rows:", len(data))
print("Total columns:", len(data.columns))

print("\nMISSING VALUES")

print(data[required_columns].isnull().sum())

print("\nINFINITE VALUES")

print(
    np.isinf(data[required_columns]).sum()
)

print("\nFEATURE STATISTICS")

print(data[required_columns].describe())

print("\nFEATURE TEST PASSED!")