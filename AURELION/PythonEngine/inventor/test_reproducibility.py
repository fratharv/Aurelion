
import hashlib
import subprocess
import sys
from pathlib import Path


PROJECT_FOLDER = Path(__file__).resolve().parent.parent

OUTPUT_FILES = [
    "market_data.csv",
    "feature_data.csv",
    "symbolic_results.csv",
    "symbolic_results_with_complexity.csv",
    "pareto_candidates.csv",
    "inventor_candidates.csv"
]


def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(
            lambda: file.read(4096),
            b""
        ):
            sha256.update(chunk)

    return sha256.hexdigest()


def run_pipeline():

    result = subprocess.run(
        [sys.executable, "-m", "inventor.main"],
        cwd=PROJECT_FOLDER,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:

        print(result.stdout)
        print(result.stderr)

        raise RuntimeError("INVENTOR pipeline failed!")


def get_output_hashes():

    output_folder = PROJECT_FOLDER / "outputs"

    hashes = {}

    for filename in OUTPUT_FILES:

        file_path = output_folder / filename

        if not file_path.exists():

            raise FileNotFoundError(
                f"Missing output file: {filename}"
            )

        hashes[filename] = calculate_hash(file_path)

    return hashes


def main():

    print("\n===== INVENTOR REPRODUCIBILITY TEST =====")

    print("\nRUN 1: Executing complete pipeline...")

    run_pipeline()

    first_hashes = get_output_hashes()

    print("First run completed.")

    print("\nRUN 2: Executing complete pipeline again...")

    run_pipeline()

    second_hashes = get_output_hashes()

    print("Second run completed.")

    print("\n===== HASH COMPARISON =====")

    all_passed = True

    for filename in OUTPUT_FILES:

        if first_hashes[filename] == second_hashes[filename]:

            print(f"PASS: {filename}")

        else:

            print(f"FAIL: {filename}")

            all_passed = False

    print("\n===== FINAL RESULT =====")

    if all_passed:

        print("ALL OUTPUT FILES ARE REPRODUCIBLE!")

    else:

        print("REPRODUCIBILITY TEST FAILED!")


if __name__ == "__main__":

    main()
