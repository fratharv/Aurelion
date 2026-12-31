

import pandas as pd

from inventor.evolution import (
    mutate_candidate,
    crossover,
    select_best,
    evolve_population
)

# STEP 1: Create initial candidates

candidates = {
    "Equation_1": ["Daily_Return"],
    "Equation_2": ["Momentum_5"],
    "Equation_3": [
        "Daily_Return",
        "Momentum_5"
    ],
    "Equation_4": [
        "Volatility_5",
        "Volume_Change"
    ],
    "Equation_5": [
        "Daily_Return",
        "Momentum_5",
        "Volatility_5"
    ],
    "Equation_6": [
        "MA_5",
        "MA_10",
        "Volume_Change"
    ]
}

# STEP 2: Create sample evaluation results

results = pd.DataFrame({
    "Candidate": [
        "Equation_1",
        "Equation_2",
        "Equation_3",
        "Equation_4",
        "Equation_5",
        "Equation_6"
    ],
    "MSE": [
        0.05,
        0.02,
        0.08,
        0.03,
        0.06,
        0.01
    ]
})

# STEP 3: Test mutation

print("\nTESTING MUTATION")

original = candidates["Equation_1"]

mutated = mutate_candidate(original)

print("Original:", original)
print("Mutated:", mutated)

assert isinstance(mutated, list)
assert len(mutated) >= 1

# STEP 4: Test crossover

print("\nTESTING CROSSOVER")

parent1 = candidates["Equation_1"]
parent2 = candidates["Equation_3"]

child = crossover(parent1, parent2)

print("Parent 1:", parent1)
print("Parent 2:", parent2)
print("Child:", child)

assert isinstance(child, list)
assert len(child) >= 1

# STEP 5: Test selection

print("\nTESTING SELECTION")

best = select_best(
    candidates,
    results,
    number_of_best=3
)

print("Selected candidates:")

for name, features in best.items():
    print(name, features)

assert len(best) == 3

# STEP 6: Test evolution

print("\nTESTING EVOLUTION")

new_population = evolve_population(
    candidates,
    results,
    population_size=10,
    number_of_best=3
)

print("New population:")

for name, features in new_population.items():
    print(name, features)

# STEP 7: Verify population

assert len(new_population) == 10

for features in new_population.values():
    assert isinstance(features, list)
    assert len(features) >= 1

print("\nALL EVOLUTION TESTS PASSED!")

