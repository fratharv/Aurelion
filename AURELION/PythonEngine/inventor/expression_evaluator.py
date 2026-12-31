

import ast
import operator
import numpy as np
import pandas as pd

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

from inventor.expression_generator import generate_candidates


AVAILABLE_FEATURES = [
    "Daily_Return",
    "MA_5",
    "MA_10",
    "Volatility_5",
    "Momentum_5",
    "Volume_Change"
]

ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow
}

ALLOWED_FUNCTIONS = {
    "abs": np.abs
}

# Numerical safety limits
MAX_ABS_VALUE = 1e6
MAX_ABS_EXPONENT = 4
MIN_DENOMINATOR = 1e-12


def validate_numeric_result(result):

    values = np.asarray(result, dtype=float)

    if not np.all(np.isfinite(values)):
        raise ValueError(
            "Expression produced NaN or infinite values."
        )

    if np.any(np.abs(values) > MAX_ABS_VALUE):
        raise ValueError(
            "Expression produced excessively large values."
        )

    return result



def safe_evaluate(node, data):

    if isinstance(node, ast.Expression):
        return safe_evaluate(node.body, data)

    elif isinstance(node, ast.Name):

        if node.id not in AVAILABLE_FEATURES:
            raise ValueError(f"Unknown feature: {node.id}")

        return validate_numeric_result(data[node.id])

    elif isinstance(node, ast.Constant):

        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return validate_numeric_result(node.value)

        raise ValueError("Invalid constant.")

    elif isinstance(node, ast.BinOp):

        left = safe_evaluate(node.left, data)
        right = safe_evaluate(node.right, data)

        operation = ALLOWED_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported operator.")

        if isinstance(node.op, ast.Div):

            denominator = np.asarray(right, dtype=float)

            if np.any(np.abs(denominator) < MIN_DENOMINATOR):
                raise ValueError(
                    "Division by zero or near-zero denominator."
                )

        if isinstance(node.op, ast.Pow):

            exponent = np.asarray(right, dtype=float)

            if np.any(np.abs(exponent) > MAX_ABS_EXPONENT):
                raise ValueError("Exponent too large.")

        with np.errstate(
            over="ignore",
            divide="ignore",
            invalid="ignore"
        ):

            result = operation(left, right)

        return validate_numeric_result(result)

    elif isinstance(node, ast.UnaryOp):

        value = safe_evaluate(node.operand, data)

        if isinstance(node.op, ast.USub):
            return validate_numeric_result(-value)

        elif isinstance(node.op, ast.UAdd):
            return validate_numeric_result(value)

        raise ValueError("Unsupported unary operator.")

    elif isinstance(node, ast.Call):

        if not isinstance(node.func, ast.Name):
            raise ValueError("Unsupported function.")

        function = ALLOWED_FUNCTIONS.get(node.func.id)

        if function is None or len(node.args) != 1:
            raise ValueError("Unsupported function.")

        value = safe_evaluate(node.args[0], data)

        with np.errstate(
            over="ignore",
            invalid="ignore"
        ):
            result = function(value)

        return validate_numeric_result(result)

    else:
        raise ValueError("Invalid expression structure.")


def evaluate_expression(expression, data):

    tree = ast.parse(expression, mode="eval")

    predictions = safe_evaluate(tree, data)

    predictions = np.asarray(predictions, dtype=float)

    if predictions.ndim == 0:
        predictions = np.full(len(data), predictions.item())

    if len(predictions) != len(data):
        raise ValueError("Incorrect prediction length.")

    if not np.all(np.isfinite(predictions)):
        raise ValueError("Invalid numerical output.")

    return predictions


def load_data():

    project_folder = Path(__file__).resolve().parent.parent

    file_path = project_folder / "outputs" / "feature_data.csv"

    if not file_path.exists():
        raise FileNotFoundError("feature_data.csv not found.")

    data = pd.read_csv(file_path)

    missing = [
        feature for feature in AVAILABLE_FEATURES
        if feature not in data.columns
    ]

    if missing:
        raise ValueError(f"Missing features: {missing}")

    return data



def standardize_features(data, train_end):

    standardized = data.copy()

    means = data.iloc[:train_end][AVAILABLE_FEATURES].mean()

    stds = data.iloc[:train_end][AVAILABLE_FEATURES].std()

    stds = stds.replace(0, 1)

    standardized[AVAILABLE_FEATURES] = (
        data[AVAILABLE_FEATURES] - means
    ) / stds

    # Validate all standardized feature values.
    for feature in AVAILABLE_FEATURES:

        standardized[feature] = validate_numeric_result(
            standardized[feature]
        )

    return standardized



def evaluate_candidates(data=None, number=30, seed=42):

    data = load_data() if data is None else data.copy()

    data["Target"] = data["Daily_Return"].shift(-1)

    data = data.replace([np.inf, -np.inf], np.nan)

    data = data.dropna(
        subset=AVAILABLE_FEATURES + ["Target"]
    ).reset_index(drop=True)

    total_rows = len(data)

    train_end = int(total_rows * 0.70)
    validation_end = int(total_rows * 0.85)

    if train_end < 10 or validation_end >= total_rows:
        raise ValueError("Not enough data for three-way evaluation.")

    # Fit scaling statistics on training data only
    scaled_data = standardize_features(data, train_end)

    candidates = generate_candidates(number, seed)

    results = []

    for name, expression in candidates.items():

        try:

            expression_values = evaluate_expression(
                expression,
                scaled_data
            )

            X_train = expression_values[:train_end].reshape(-1, 1)

            y_train = data["Target"].iloc[:train_end].to_numpy()

            X_validation = expression_values[
                train_end:validation_end
            ].reshape(-1, 1)

            y_validation = data["Target"].iloc[
                train_end:validation_end
            ].to_numpy()

            # Fit coefficients using training data only
            model = LinearRegression()

            model.fit(X_train, y_train)

            
            validation_predictions = model.predict(X_validation)

            validation_predictions = validate_numeric_result(
             validation_predictions
)

            validation_mse = mean_squared_error(
             y_validation,
             validation_predictions
)  

            validation_mse = validate_numeric_result(validation_mse)


            results.append({
                "Candidate": name,
                "Expression": expression,
                "Coefficient": float(model.coef_[0]),
                "Intercept": float(model.intercept_),
                "Validation_MSE": float(validation_mse),
                "Status": "VALID"
            })

        except (ValueError, TypeError, OverflowError, ZeroDivisionError) as error:

            results.append({
                "Candidate": name,
                "Expression": expression,
                "Coefficient": np.nan,
                "Intercept": np.nan,
                "Validation_MSE": np.nan,
                "Status": f"INVALID: {error}"
            })

    results = pd.DataFrame(results)

    return results, data, scaled_data, train_end, validation_end


def main():

    print("\n===== AURELION IMPROVED EXPRESSION EVALUATOR =====")

    results, data, scaled_data, train_end, validation_end = (
        evaluate_candidates()
    )

    valid_results = results[
        results["Status"] == "VALID"
    ].copy()

    valid_results = valid_results.sort_values(
        by="Validation_MSE",
        ascending=True
    )

    if valid_results.empty:
        raise ValueError("No valid expressions were generated.")

    # Select the best candidate using validation data
    best = valid_results.iloc[0]

    best_expression = best["Expression"]

    # Recalculate its expression values
    expression_values = evaluate_expression(
        best_expression,
        scaled_data
    )

    X_train = expression_values[:train_end].reshape(-1, 1)

    y_train = data["Target"].iloc[:train_end].to_numpy()

    X_test = expression_values[validation_end:].reshape(-1, 1)

    y_test = data["Target"].iloc[validation_end:].to_numpy()

    # Refit selected candidate on training + validation data
    final_model = LinearRegression()

    final_model.fit(
        expression_values[:validation_end].reshape(-1, 1),
        data["Target"].iloc[:validation_end].to_numpy()
    )

    
    test_predictions = final_model.predict(X_test)

    test_predictions = validate_numeric_result(
    test_predictions
)

    test_mse = mean_squared_error(
    y_test,
    test_predictions
)

    test_mse = validate_numeric_result(test_mse)


    project_folder = Path(__file__).resolve().parent.parent

    output_folder = project_folder / "outputs"

    output_folder.mkdir(parents=True, exist_ok=True)

    results_file = output_folder / "symbolic_results.csv"

    results.to_csv(results_file, index=False)

    print("\nDATA SPLIT")
    print("Training rows:", train_end)
    print("Validation rows:", validation_end - train_end)
    print("Final test rows:", len(y_test))

    print("\nCANDIDATE SUMMARY")
    print("Total:", len(results))
    print("Valid:", len(valid_results))
    print("Invalid:", len(results) - len(valid_results))

    print("\nTOP 10 VALID CANDIDATES")

    print(
        valid_results.head(10).to_string(index=False)
    )

    print("\nBEST VALIDATION CANDIDATE")
    print("Expression:", best_expression)
    print("Validation MSE:", best["Validation_MSE"])

    print("\nFINAL HOLDOUT TEST RESULT")
    print("Test MSE:", test_mse)

    print("\nResults saved to:", results_file)

    print("\nEVALUATION COMPLETE!")


if __name__ == "__main__":
    main()
