
import numpy as np
import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

from inventor.data import generate_synthetic_data
from inventor.features import generate_features
from inventor.expression_generator import generate_candidates
from inventor.expression_evaluator import (
    AVAILABLE_FEATURES,
    standardize_features,
    evaluate_expression
)


SEEDS = [42, 7, 21, 100, 2026]


def test_single_dataset(seed):

    print(f"\nTesting random seed: {seed}")

    # Generate a fresh dataset in memory.
    data = generate_synthetic_data(
        days=100,
        seed=seed
    )

    # Generate mathematical features.
    data = generate_features(data)

    # Generate the next-day return target.
    data["Target"] = data["Daily_Return"].shift(-1)

    # Remove invalid and missing rows.
    data = data.replace([np.inf, -np.inf], np.nan)

    data = data.dropna(
        subset=AVAILABLE_FEATURES + ["Target"]
    ).reset_index(drop=True)

    total_rows = len(data)

    train_end = int(total_rows * 0.70)
    validation_end = int(total_rows * 0.85)

    if train_end < 10 or validation_end >= total_rows:
        raise ValueError("Not enough data for evaluation.")

    # Standardise using training data only.
    scaled_data = standardize_features(
        data,
        train_end
    )

    # Use the same 30 generated candidates.
    candidates = generate_candidates(30)

    results = []

    for name, expression in candidates.items():

        try:

            expression_values = evaluate_expression(
                expression,
                scaled_data
            )

            X_train = expression_values[
                :train_end
            ].reshape(-1, 1)

            y_train = data["Target"].iloc[
                :train_end
            ].to_numpy()

            X_validation = expression_values[
                train_end:validation_end
            ].reshape(-1, 1)

            y_validation = data["Target"].iloc[
                train_end:validation_end
            ].to_numpy()

            model = LinearRegression()

            model.fit(X_train, y_train)

            predictions = model.predict(X_validation)

            if not np.all(np.isfinite(predictions)):
                raise ValueError("Invalid predictions.")

            mse = mean_squared_error(
                y_validation,
                predictions
            )

            if not np.isfinite(mse):
                raise ValueError("Invalid validation MSE.")

            results.append({
                "Candidate": name,
                "Expression": expression,
                "Validation_MSE": float(mse)
            })

        except (
            ValueError,
            TypeError,
            OverflowError,
            ZeroDivisionError
        ):
            continue

    if not results:
        raise ValueError(
            f"No valid candidates for seed {seed}."
        )

    results = pd.DataFrame(results)

    best = results.loc[
        results["Validation_MSE"].idxmin()
    ]

    print("Total candidates:", len(candidates))
    print("Valid candidates:", len(results))
    print("Invalid candidates:", len(candidates) - len(results))
    print("Best candidate:", best["Candidate"])
    print("Best expression:", best["Expression"])
    print("Best validation MSE:", best["Validation_MSE"])

    return {
        "Seed": seed,
        "Total_Candidates": len(candidates),
        "Valid_Candidates": len(results),
        "Invalid_Candidates": len(candidates) - len(results),
        "Best_Candidate": best["Candidate"],
        "Best_Expression": best["Expression"],
        "Best_Validation_MSE": best["Validation_MSE"]
    }


def main():

    print("\n===== INVENTOR ROBUSTNESS TEST =====")

    all_results = []

    for seed in SEEDS:

        result = test_single_dataset(seed)

        all_results.append(result)

    summary = pd.DataFrame(all_results)

    print("\n===== ROBUSTNESS SUMMARY =====")

    print(summary.to_string(index=False))

    print("\n===== FINAL CHECKS =====")

    if (summary["Valid_Candidates"] == 30).all():
        print("PASS: All 30 candidates valid across all datasets.")
    else:
        print("WARNING: Some candidates were invalid.")

    if (summary["Invalid_Candidates"] == 0).all():
        print("PASS: No invalid candidates across all datasets.")
    else:
        print("WARNING: Invalid candidates detected.")

    if summary["Best_Validation_MSE"].notna().all():
        print("PASS: All datasets produced a valid best MSE.")
    else:
        print("FAIL: Missing validation results.")

    print("\nROBUSTNESS TEST COMPLETED!")


if __name__ == "__main__":
    main()
