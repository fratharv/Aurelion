

import subprocess
import sys


def run_module(module_name):

    print("\n" + "=" * 60)
    print(f"RUNNING: {module_name}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, "-m", f"inventor.{module_name}"],
        check=False
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"{module_name} failed. "
            "Pipeline stopped to prevent incomplete results."
        )

    print(f"\n{module_name} completed successfully.")


def main():

    print("\n")
    print("=" * 60)
    print("          AURELION - INVENTOR PIPELINE")
    print("=" * 60)

    modules = [
        "data",
        "features",
        "expression_generator",
        "expression_evaluator",
        "complexity_analysis",
        "candidate_ranker",
        "inventor_export"
    ]

    for module in modules:
        run_module(module)

    print("\n")
    print("=" * 60)
    print("       INVENTOR PIPELINE COMPLETED")
    print("=" * 60)

    print("\nFinal output:")
    print("outputs/inventor_candidates.csv")


if __name__ == "__main__":
    main()
