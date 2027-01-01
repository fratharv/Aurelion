
import numpy as np
import random
from copy import deepcopy


# Available features in the INVENTOR module
AVAILABLE_FEATURES = [
    "Daily_Return",
    "MA_5",
    "MA_10",
    "Volatility_5",
    "Momentum_5",
    "Volume_Change"
]


# STEP 1: Mutate an existing candidate


def mutate_candidate(
    features,
    available_features=None,
    max_features=3
):

    if available_features is None:
        available_features = AVAILABLE_FEATURES

    new_features = deepcopy(features)

    mutation_type = random.choice([
        "add",
        "remove",
        "replace"
    ])

    if mutation_type == "add":

        possible_features = [
            f for f in available_features
            if f not in new_features
        ]

        if possible_features and len(new_features) < max_features:
            new_features.append(
                random.choice(possible_features)
            )

    elif mutation_type == "remove":

        if len(new_features) > 1:
            new_features.remove(
                random.choice(new_features)
            )

    elif mutation_type == "replace":

        possible_features = [
            f for f in available_features
            if f not in new_features
        ]

        if possible_features and new_features:

            index = random.randrange(len(new_features))

            new_features[index] = random.choice(
                possible_features
            )

    return new_features


def crossover(
    parent1,
    parent2,
    max_features=3
):

    combined_features = list(
        dict.fromkeys(parent1 + parent2)
    )

    random.shuffle(combined_features)

    child_features = combined_features[:max_features]

    if not child_features:
        child_features = [
            random.choice(combined_features)
        ]

    return child_features


# STEP 3: Select the best candidates


def select_best(candidates, results, number_of_best=3):

    evaluated_candidates = []

    for name, features in candidates.items():

        matching_result = results[
            results["Candidate"] == name
        ]

        if matching_result.empty:
            continue

        mse = matching_result.iloc[0]["MSE"]

        try:
            mse = float(mse)
        except (TypeError, ValueError):
            continue

        if not np.isfinite(mse) or mse < 0:
            continue

        evaluated_candidates.append(
            (name, features, mse)
        )

    # Sort candidates by MSE
    evaluated_candidates.sort(
        key=lambda item: item[2]
    )

    best_candidates = evaluated_candidates[
        :number_of_best
    ]

    return {
        name: features
        for name, features, mse in best_candidates
    }


# STEP 4: Generate a new population


def evolve_population(
    candidates,
    results,
    population_size=20,
    number_of_best=5,
    max_features=3
):

    if population_size < 1:
        raise ValueError("Population size must be at least 1.")

    if number_of_best < 1:
        raise ValueError("Number of best candidates must be at least 1.")

    best_candidates = select_best(
        candidates,
        results,
        number_of_best
    )

    if not best_candidates:
        raise ValueError("No valid candidates available.")

    parents = list(best_candidates.values())

    new_population = {}

    seen = set()

    # Preserve unique elite candidates

    for index, features in enumerate(parents):

        if len(new_population) >= population_size:
            break

        key = tuple(sorted(features))

        if key in seen:
            continue

        new_population[f"Elite_{index + 1}"] = deepcopy(features)

        seen.add(key)

    attempts = 0
    max_attempts = population_size * 100

    # Generate new unique candidates

    while (
        len(new_population) < population_size
        and attempts < max_attempts
    ):

        attempts += 1

        parent1 = random.choice(parents)
        parent2 = random.choice(parents)

        child = crossover(
            parent1,
            parent2,
            max_features=max_features
        )

        child = mutate_candidate(
            child,
            max_features=max_features
        )

        key = tuple(sorted(child))

        if key in seen:
            continue

        candidate_name = f"Evolution_{len(new_population) + 1}"

        new_population[candidate_name] = child

        seen.add(key)

    if len(new_population) < population_size:
        raise ValueError(
            "Could not generate enough unique candidates. "
            "Try a smaller population size."
        )

    return new_population
