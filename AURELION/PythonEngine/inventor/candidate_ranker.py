
import pandas as pd


def find_pareto_candidates(data):

    results = data.copy()

    # A candidate without an error value can never be Pareto-optimal.
    results["Pareto_Optimal"] = results["Validation_MSE"].notna()

    for i, candidate in results.iterrows():

        if not results.at[i, "Pareto_Optimal"]:
            continue

        for j, other in results.iterrows():

            if i == j:
                continue

            # Does another candidate perform at least as well
            # on both objectives and strictly better on one?
            better_mse = (
                other["Validation_MSE"] <= candidate["Validation_MSE"]
            )

            simpler = (
                other["Complexity_Score"] <= candidate["Complexity_Score"]
            )

            strictly_better = (
                other["Validation_MSE"] < candidate["Validation_MSE"]
                or
                other["Complexity_Score"] < candidate["Complexity_Score"]
            )

            if better_mse and simpler and strictly_better:

                results.at[i, "Pareto_Optimal"] = False
                break

    return results


def main():

    print("\n===== AURELION PARETO CANDIDATE RANKER =====")

    data = pd.read_csv(
        "outputs/symbolic_results_with_complexity.csv"
    )

    ranked = find_pareto_candidates(data)

    # Show Pareto-optimal candidates first
    ranked = ranked.sort_values(
        ["Pareto_Optimal", "Validation_MSE"],
        ascending=[False, True]
    )

    ranked.to_csv(
        "outputs/pareto_candidates.csv",
        index=False
    )

    pareto = ranked[ranked["Pareto_Optimal"]]

    print("\nTOTAL CANDIDATES:", len(ranked))

    print("PARETO-OPTIMAL CANDIDATES:", len(pareto))

    print("\nPARETO-OPTIMAL EXPRESSIONS:")

    print(
        pareto[
            [
                "Candidate",
                "Expression",
                "Validation_MSE",
                "Complexity_Score"
            ]
        ].to_string(index=False)
    )

    print("\nResults saved to outputs/pareto_candidates.csv")

    print("\nPARETO RANKING COMPLETE!")


if __name__ == "__main__":
    main()
