
import ast


def calculate_complexity(expression):
    """
    Calculate the mathematical complexity of an expression.

    Higher score = more complex expression.
    """

    try:
        tree = ast.parse(expression, mode="eval")

    except SyntaxError:
        return None

    total_nodes = 0
    operator_count = 0
    feature_count = 0
    function_count = 0

    for node in ast.walk(tree):

        # Count all mathematical expression components
        total_nodes += 1

        # Count mathematical operators
        if isinstance(node, (
            ast.Add,
            ast.Sub,
            ast.Mult,
            ast.Div,
            ast.Pow
        )):
            operator_count += 1

        # Count feature variables
        if isinstance(node, ast.Name):
            feature_count += 1

        # Count functions such as abs()
        if isinstance(node, ast.Call):
            function_count += 1

    # Weighted complexity score
    complexity_score = (
        total_nodes
        + (operator_count * 2)
        + (feature_count * 1)
        + (function_count * 2)
    )

    return {
        "Total_Nodes": total_nodes,
        "Operator_Count": operator_count,
        "Feature_Count": feature_count,
        "Function_Count": function_count,
        "Complexity_Score": complexity_score
    }


def main():

    print("\n===== AURELION COMPLEXITY SCORER =====")

    test_expressions = [
        "Daily_Return + Momentum_5",

        "Daily_Return * Momentum_5",

        "((Daily_Return * Momentum_5) + Volume_Change)",

        "((Daily_Return - MA_5) / (1 + abs(MA_10)))"
    ]

    for expression in test_expressions:

        result = calculate_complexity(expression)

        print("\nExpression:", expression)

        if result is not None:
            for key, value in result.items():
                print(f"{key}: {value}")

        else:
            print("Invalid expression")

    print("\nCOMPLEXITY SCORING COMPLETE!")


if __name__ == "__main__":
    main()
