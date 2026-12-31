
import pandas as pd
import numpy as np

from pathlib import Path


# STEP 1: Locate expression results

project_folder = Path(__file__).resolve().parent.parent

file_path = project_folder / "outputs" / "expression_results.csv"


# STEP 2: Load results

results = pd.read_csv(file_path)
if results.empty:
    raise ValueError(
        "Expression results file is empty."
    )

# STEP 3: Check required columns

required_columns = [
    "Candidate",
    "Equation",
    "Features",
    "MSE"
]

print("\nCHECKING RESULT COLUMNS")

for column in required_columns:

    if column in results.columns:
        print(column, "FOUND")

    else:
        print(column, "MISSING")


# STEP 4: Check number of candidates

print("\nNUMBER OF CANDIDATES:", len(results))


# STEP 5: Check MSE values

print("\nMSE VALUES")

print(results[["Candidate", "MSE"]])


# STEP 6: Check numerical validity

valid_mse = (
    np.isfinite(results["MSE"]).all()
    and (results["MSE"] >= 0).all()
)

print("\nARE ALL MSE VALUES VALID?", valid_mse)


# STEP 7: Identify best candidate

valid_results = results[
    np.isfinite(results["MSE"]) &
    (results["MSE"] >= 0)
]

if valid_results.empty:
    raise ValueError(
        "No valid candidates found."
    )

best_candidate = valid_results.loc[
    valid_results["MSE"].idxmin()
]

print("\nBEST CANDIDATE")

print(best_candidate)


# STEP 8: Final verification

if (
    len(results) == 41
    and all(column in results.columns for column in required_columns)
    and valid_mse
):

    print("\nEXPRESSION TEST PASSED!")

else:

    print("\nEXPRESSION TEST FAILED!")
