
import pandas as pd

from inventor.complexity import calculate_complexity


def main():

    print("\n===== AURELION CANDIDATE COMPLEXITY ANALYSIS =====")

    # Load previously evaluated candidates
    data = pd.read_csv("outputs/symbolic_results.csv")

    # Calculate complexity for every expression
    complexity_results = []

    for expression in data["Expression"]:

        result = calculate_complexity(expression)

        if result is not None:
            complexity_results.append(result)

        else:
            complexity_results.append({
                "Total_Nodes": None,
                "Operator_Count": None,
                "Feature_Count": None,
                "Function_Count": None,
                "Complexity_Score": None
            })

    # Add complexity information to candidate data
    complexity_data = pd.DataFrame(complexity_results)

    final_data = pd.concat(
        [data, complexity_data],
        axis=1
    )

    # Save the updated results separately
    final_data.to_csv(
        "outputs/symbolic_results_with_complexity.csv",
        index=False
    )

    print("\nTOTAL CANDIDATES:", len(final_data))

    print("\nFIRST 10 CANDIDATES:")

    print(
        final_data[
            ["Candidate", "Expression", "Validation_MSE", "Complexity_Score"]
        ].head(10).to_string(index=False)
    )

    print("\nCOMPLEXITY SUMMARY:")

    print(final_data["Complexity_Score"].describe())

    print("\nResults saved to:")
    print("outputs/symbolic_results_with_complexity.csv")

    print("\nCOMPLEXITY ANALYSIS COMPLETE!")


if __name__ == "__main__":
    main()
