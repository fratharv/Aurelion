
import numpy as np
import pandas as pd

from inventor.expression_evaluator import evaluate_expression


def run_test(name, expression, data, should_pass):

    try:
        evaluate_expression(expression, data)

        if should_pass:
            print(f"PASS: {name}")
        else:
            raise AssertionError(
                f"FAIL: {name} should have been rejected."
            )

    except (ValueError, TypeError, OverflowError, ZeroDivisionError):

        if should_pass:
            raise AssertionError(
                f"FAIL: {name} should have been accepted."
            )

        print(f"PASS: {name} correctly rejected.")


def main():

    print("\n===== NUMERICAL SAFETY TESTS =====")

    data = pd.DataFrame({
        "Daily_Return": [0.01, 0.02],
        "MA_5": [0.5, 0.6],
        "MA_10": [0.7, 0.8],
        "Volatility_5": [0.1, 0.2],
        "Momentum_5": [0.03, 0.04],
        "Volume_Change": [0.05, 0.06]
    })

    run_test(
        "Normal expression",
        "(MA_5 + MA_10)",
        data,
        True
    )

    run_test(
        "Division by zero",
        "(MA_5 / (MA_5 - MA_5))",
        data,
        False
    )

    run_test(
        "Near-zero denominator",
        "(MA_5 / 0.0000000000001)",
        data,
        False
    )

    run_test(
        "Excessively large multiplication",
        "(MA_5 * 1000000000000)",
        data,
        False
    )

    run_test(
        "Excessively large exponent",
        "(MA_5 ** 5)",
        data,
        False
    )

    print("\nALL NUMERICAL SAFETY TESTS COMPLETED!")


if __name__ == "__main__":
    main()
