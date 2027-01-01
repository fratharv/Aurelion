

import os
import ast
import pandas as pd


def test_inventor_export():

    print("\n===== TESTING INVENTOR EXPORT =====")

    file_path = "outputs/inventor_candidates.csv"

    # TEST 1: Check whether file exists

    assert os.path.exists(file_path), "Export file is missing!"

    print("TEST 1 PASSED: Export file exists")

    data = pd.read_csv(file_path)

    # TEST 2: Check candidate count

    assert len(data) == 30, (
        f"Expected 30 candidates, found {len(data)}"
    )

    print("TEST 2 PASSED: 30 candidates found")

    # TEST 3: Check required columns

    required_columns = [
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

    for column in required_columns:
        assert column in data.columns, (
            f"Missing column: {column}"
        )

    print("TEST 3 PASSED: All required columns exist")

    # TEST 4: Check mathematical expression syntax

    for expression in data["Expression"]:

        ast.parse(expression, mode="eval")

    print("TEST 4 PASSED: All expressions have valid syntax")

    # TEST 5: Check Pareto-optimal candidates

    pareto_count = (
        data["Selection_Status"] == "PARETO_OPTIMAL"
    ).sum()

    assert 1 <= pareto_count <= len(data), (
        "Invalid Pareto-optimal candidate count!"
    )

    print(
        f"TEST 5 PASSED: {pareto_count} "
        "Pareto-optimal candidates found"
    )

    # TEST 6: Check complexity scores

    assert data["Complexity_Score"].notna().all()

    assert (data["Complexity_Score"] >= 0).all()

    print("TEST 6 PASSED: Complexity scores are valid")

    # TEST 7: Check evaluation status

    assert (data["Status"] == "VALID").all()

    print("TEST 7 PASSED: All candidates are valid")

    # TEST 8: Check validation MSE

    assert data["Validation_MSE"].notna().all()

    assert (data["Validation_MSE"] >= 0).all()

    print("TEST 8 PASSED: Validation MSE values are valid")

    # TEST 9: Check candidate uniqueness

    assert data["Candidate"].is_unique

    print("TEST 9 PASSED: Candidate IDs are unique")

    print("\nALL INVENTOR EXPORT TESTS PASSED!")


if __name__ == "__main__":

    test_inventor_export()
