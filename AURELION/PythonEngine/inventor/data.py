
import numpy as np
import pandas as pd
from pathlib import Path


def generate_synthetic_data(days=100, seed=42):

    # Generate reproducible random data
    np.random.seed(seed)

    # Generate dates
    dates = pd.date_range(
        start="2026-01-01",
        periods=days,
        freq="D"
    )

    # Generate daily price changes
    returns = np.random.normal(
        loc=0.001,
        scale=0.015,
        size=days
    )

    # Generate closing prices
    close = 100 * np.cumprod(1 + returns)

    # Generate opening prices
    open_price = close * (
        1 + np.random.normal(0, 0.003, days)
    )

    # Generate high and low prices
    high = np.maximum(open_price, close) * (
        1 + np.random.uniform(0, 0.01, days)
    )

    low = np.minimum(open_price, close) * (
        1 - np.random.uniform(0, 0.01, days)
    )

    # Generate trading volume
    volume = np.random.randint(
        1000, 10000, days
    )

    # Organise everything into a table
    data = pd.DataFrame({
        "Date": dates,
        "Open": open_price,
        "High": high,
        "Low": low,
        "Close": close,
        "Volume": volume
    })

    return data


def save_data(data):

    # Find the main AURELION folder
    project_folder = Path(__file__).resolve().parent.parent

    # Find the outputs folder
    output_folder = project_folder / "outputs"

    # Create outputs folder if needed
    output_folder.mkdir(exist_ok=True)

    # Save the dataset
    file_path = output_folder / "market_data.csv"

    data.to_csv(file_path, index=False)

    print("Dataset successfully saved!")
    print(file_path)


if __name__ == "__main__":

    data = generate_synthetic_data()

    print("\nFirst five rows of data:")
    print(data.head())

    save_data(data)
