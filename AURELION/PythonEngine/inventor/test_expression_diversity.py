
import ast
from collections import Counter

from inventor.expression_generator import generate_candidates


def get_expression_details(expression):

    tree = ast.parse(expression, mode="eval")

    features = sorted({
        node.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Name)
        and node.id != "abs"
    })

    operators = sorted({
        type(node.op).__name__
        for node in ast.walk(tree)
        if isinstance(node, ast.BinOp)
    })

    return features, operators


def main():

    print("\n===== EXPRESSION DIVERSITY AUDIT =====")

    candidates = generate_candidates(30)

    feature_combinations = Counter()
    operator_combinations = Counter()
    feature_frequency = Counter()

    for name, expression in candidates.items():

        features, operators = get_expression_details(
            expression
        )

        feature_combinations[tuple(features)] += 1
        operator_combinations[tuple(operators)] += 1

        feature_frequency.update(features)

    print("\nTOTAL CANDIDATES:", len(candidates))

    print(
        "Unique feature combinations:",
        len(feature_combinations)
    )

    print(
        "Unique operator combinations:",
        len(operator_combinations)
    )

    print("\nFEATURE USAGE")

    for feature, count in feature_frequency.most_common():

        print(f"{feature}: {count}")

    print("\nMOST COMMON FEATURE COMBINATIONS")

    for combination, count in feature_combinations.most_common(10):

        print(f"{combination}: {count}")

    print("\nOPERATOR COMBINATIONS")

    for combination, count in operator_combinations.most_common():

        print(f"{combination}: {count}")

    print("\nEXPRESSION DIVERSITY AUDIT COMPLETED!")


if __name__ == "__main__":
    main()
