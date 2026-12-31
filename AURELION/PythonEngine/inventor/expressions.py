

import numpy as np
import pandas as pd

from pathlib import Path
from itertools import combinations

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error


# STEP 1: Define available mathematical features

FEATURE_COLUMNS = [
    "Daily_Return",
    "MA_5",
    "MA_10",
    "Volatility_5",
    "Momentum_5",
    "Volume_Change"
]


# STEP 2: Load feature data

def load_feature_data():

    project_folder = Path(__file__).resolve().parent.parent

    file_path = project_folder / "outputs" / "feature_data.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            "feature_data.csv not found. Run inventor.features first."
        )

    data = pd.read_csv(file_path)

    return data


# STEP 3: Prepare input features and target

def prepare_data(data):

    data = data.copy()

    missing_columns = [
        col for col in FEATURE_COLUMNS
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing feature columns: {missing_columns}"
        )

    data["Target"] = data["Daily_Return"].shift(-1)

    data = data.replace(
        [np.inf, -np.inf],
        np.nan
    )

    data = data.dropna(
        subset=FEATURE_COLUMNS + ["Target"]
    )

    if len(data) < 10:
        raise ValueError(
            "Not enough valid rows for candidate evaluation."
        )

    return data


# STEP 4: Generate candidates automatically

def generate_candidates(
    feature_columns=None,
    max_features=3
):

    if feature_columns is None:
        feature_columns = FEATURE_COLUMNS

    if max_features < 1:
        raise ValueError(
            "max_features must be at least 1."
        )

    max_features = min(
        max_features,
        len(feature_columns)
    )

    candidates = {}

    candidate_number = 1

    for size in range(1, max_features + 1):

        for selected_features in combinations(
            feature_columns,
            size
        ):

            name = f"Equation_{candidate_number:03d}"

            candidates[name] = list(selected_features)

            candidate_number += 1

    return candidates


# STEP 5: Evaluate candidates

def evaluate_candidates(data, candidates):

    results = []

    split = int(len(data) * 0.8)

    if split < 2 or split >= len(data):
        raise ValueError(
            "Not enough rows for chronological train/test split."
        )

    y = data["Target"]

    for name, features in candidates.items():

        X = data[features]

        X_train = X.iloc[:split]
        X_test = X.iloc[split:]

        y_train = y.iloc[:split]
        y_test = y.iloc[split:]

        model = LinearRegression()

        model.fit(
            X_train,
            y_train
        )

        predictions = model.predict(X_test)

        mse = mean_squared_error(
            y_test,
            predictions
        )

        # Display the fitted mathematical equation

        terms = []

        for coefficient, feature in zip(
            model.coef_,
            features
        ):

            terms.append(
                f"({coefficient:.6f} * {feature})"
            )

        equation = " + ".join(terms)

        equation += f" + ({model.intercept_:.6f})"

        results.append({

            "Candidate": name,

            "Equation": equation,

            "Features": ", ".join(features),

            "Number_of_Features": len(features),

            "Train_Rows": len(X_train),

            "Test_Rows": len(X_test),

            "MSE": float(mse)

        })

    return pd.DataFrame(results)


# STEP 6: Main function

def main():

    print("\nLOADING FEATURE DATA...")

    raw_data = load_feature_data()

    data = prepare_data(raw_data)

    print("Valid rows:", len(data))

    print("\nGENERATING MATHEMATICAL CANDIDATES...")

    candidates = generate_candidates(
        max_features=3
    )

    print(
        "Total candidates generated:",
        len(candidates)
    )

    print("\nEVALUATING CANDIDATES...")

    results = evaluate_candidates(
        data,
        candidates
    )

    results = results.sort_values(
        by="MSE",
        ascending=True
    )

    project_folder = Path(__file__).resolve().parent.parent

    output_folder = project_folder / "outputs"

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = output_folder / "expression_results.csv"

    results.to_csv(
        output_file,
        index=False
    )

    print("\nCANDIDATE GENERATION COMPLETE!")

    print("\nTOP 10 CANDIDATES:")

    print(
        results.head(10).to_string(index=False)
    )

    print("\nTOTAL CANDIDATES:", len(results))

    print("\nRESULTS SAVED AT:", output_file)


if __name__ == "__main__":

    main()
