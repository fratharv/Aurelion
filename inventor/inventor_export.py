
import ast
import pandas as pd


AVAILABLE_FEATURES = [
    "Daily_Return",
    "MA_5",
    "MA_10",
    "Volatility_5",
    "Momentum_5",
    "Volume_Change"
]


def extract_features(expression):

    tree = ast.parse(expression, mode="eval")

    used_features = set()

    for node in ast.walk(tree):

        if isinstance(node, ast.Name):
            if node.id in AVAILABLE_FEATURES:
                used_features.add(node.id)

    return ", ".join(
        feature for feature in AVAILABLE_FEATURES
        if feature in used_features
    )


def extract_operators(expression):

    tree = ast.parse(expression, mode="eval")

    operator_names = {
        ast.Add: "+",
        ast.Sub: "-",
        ast.Mult: "*",
        ast.Div: "/",
        ast.Pow: "**"
    }

    used_operators = set()

    for node in ast.walk(tree):

        if type(node) in operator_names:
            used_operators.add(operator_names[type(node)])

    return ", ".join(sorted(used_operators))


def main():

    print("\n===== AURELION INVENTOR FINAL EXPORT =====")

    # Load all evaluated candidates
    data = pd.read_csv("outputs/pareto_candidates.csv")

    # Extract mathematical information
    data["Features"] = data["Expression"].apply(extract_features)

    data["Operators"] = data["Expression"].apply(
    lambda expression: extract_operators(expression) or "None"
)

    # Add a clear selection label
    data["Selection_Status"] = data["Pareto_Optimal"].apply(
        lambda value: "PARETO_OPTIMAL" if value else "DOMINATED"
    )

    # Arrange candidates: Pareto-optimal first
    data = data.sort_values(
        ["Pareto_Optimal", "Validation_MSE"],
        ascending=[False, True]
    )

    # Select clean columns for other modules
    export_columns = [
        "Candidate",
        "Expression",
        "Features",
        "Operators",
        "Coefficient",
        "Intercept",
        "Validation_MSE",
        "Complexity_Score",
        "Selection_Status",
        "Status"
    ]

    final_data = data[export_columns].copy()

    # Save final INVENTOR output
    final_data.to_csv(
        "outputs/inventor_candidates.csv",
        index=False
    )

    print("\nTOTAL CANDIDATES:", len(final_data))

    print(
        "PARETO-OPTIMAL:",
        (final_data["Selection_Status"] == "PARETO_OPTIMAL").sum()
    )

    print("\nFINAL CANDIDATE EXPORT:")

    print(final_data.head(10).to_string(index=False))

    print("\nSaved to outputs/inventor_candidates.csv")

    print("\nINVENTOR EXPORT COMPLETE!")


if __name__ == "__main__":
    main()
