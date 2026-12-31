

import random
from itertools import combinations

RANDOM_SEED = 42

AVAILABLE_FEATURES = [
    "Daily_Return",
    "MA_5",
    "MA_10",
    "Volatility_5",
    "Momentum_5",
    "Volume_Change"
]

OPERATORS = ["+", "-", "*", "/"]


def generate_simple_expressions():

    expressions = []

    for feature1, feature2 in combinations(
        AVAILABLE_FEATURES, 2
    ):

        for operator in OPERATORS:

            expressions.append(
                f"({feature1} {operator} {feature2})"
            )

    return expressions


def generate_nested_expressions():

    expressions = []

    for feature1, feature2, feature3 in combinations(
        AVAILABLE_FEATURES, 3
    ):

        patterns = [
            f"(({feature1} + {feature2}) * {feature3})",

            f"(({feature1} - {feature2}) / "
            f"(1 + abs({feature3})))",

            f"(({feature1} * {feature2}) + {feature3})",

            f"(({feature1} / "
            f"(1 + abs({feature2}))) + {feature3})",

            f"(({feature1} + {feature2}) - {feature3})",

            f"(({feature1} * {feature2}) - {feature3})"
        ]

        expressions.extend(patterns)

    return expressions


def generate_single_feature_expressions():

    expressions = []

    for feature in AVAILABLE_FEATURES:

        expressions.extend([
            f"abs({feature})",
            f"({feature} * {feature})",
            f"({feature} + 1)"
        ])

    return expressions



def generate_candidates(number_of_candidates=30, seed=RANDOM_SEED):
    """Pass None as the number to get every expression in the pool."""

    if number_of_candidates is None:
        pool = dict.fromkeys(
            generate_simple_expressions()
            + generate_nested_expressions()
            + generate_single_feature_expressions()
        )
        return {f"Symbolic_{i}": e for i, e in enumerate(pool, 1)}

    rng = random.Random(seed)

    simple = generate_simple_expressions()
    nested = generate_nested_expressions()
    single = generate_single_feature_expressions()

    # Remove duplicates while preserving order.
    simple = list(dict.fromkeys(simple))
    nested = list(dict.fromkeys(nested))
    single = list(dict.fromkeys(single))

    # Shuffle each category independently.
    rng.shuffle(simple)
    rng.shuffle(nested)
    rng.shuffle(single)

    # Calculate balanced allocation.
    categories = [
        simple,
        nested,
        single
    ]

    base_count = number_of_candidates // 3
    remainder = number_of_candidates % 3

    selected = []

    for index, category in enumerate(categories):

        count = base_count

        if index < remainder:
            count += 1

        selected.extend(category[:count])

    # Shuffle final candidate order.
    rng.shuffle(selected)

    candidates = {}

    for index, expression in enumerate(
        selected,
        start=1
    ):

        candidates[f"Symbolic_{index}"] = expression

    return candidates


def main():

    print("\n===== AURELION SYMBOLIC EXPRESSION GENERATOR =====")

    simple = generate_simple_expressions()
    nested = generate_nested_expressions()
    single = generate_single_feature_expressions()

    print("\nEXPRESSION POOL SUMMARY")

    print("Simple expressions:", len(simple))
    print("Nested expressions:", len(nested))
    print("Single-feature expressions:", len(single))

    all_expressions = list(dict.fromkeys(
        simple + nested + single
    ))

    print("Unique expressions:", len(all_expressions))

    candidates = generate_candidates(30)

    print("\nSelected candidates:", len(candidates))

    print("\nFIRST 10 MATHEMATICAL EXPRESSIONS")

    for name, expression in list(candidates.items())[:10]:

        print(f"{name}: {expression}")

    print("\nSYMBOLIC GENERATION COMPLETE!")


if __name__ == "__main__":
    main()
