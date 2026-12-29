
import pandas as pd
from pathlib import Path


# STEP 1: Calculate daily returns

def calculate_returns(data):

    data["Daily_Return"] = data["Close"].pct_change(fill_method=None)

    return data


# STEP 2: Calculate moving averages

def calculate_moving_average(data):

    data["MA_5"] = data["Close"].rolling(window=5).mean()

    data["MA_10"] = data["Close"].rolling(window=10).mean()

    return data


# STEP 3: Calculate volatility

def calculate_volatility(data):

    data["Volatility_5"] = (
        data["Daily_Return"].rolling(window=5).std()
    )

    return data


# STEP 4: Calculate momentum

def calculate_momentum(data):

    data["Momentum_5"] = (
        data["Close"] / data["Close"].shift(5)
    ) - 1

    return data


# STEP 5: Calculate volume changes

def calculate_volume_change(data):

    data["Volume_Change"] = data["Volume"].pct_change(
        fill_method=None
    )

    return data


# STEP 6: Combine all mathematical features

def generate_features(data):

    data = calculate_returns(data)

    data = calculate_moving_average(data)

    data = calculate_volatility(data)

    data = calculate_momentum(data)

    data = calculate_volume_change(data)

    return data


# STEP 7: Run the complete feature generation process

def main():

    # Locate the project folder
    project_folder = Path(__file__).resolve().parent.parent

    # Locate the input dataset
    input_file = project_folder / "outputs" / "market_data.csv"

    # Read the dataset
    if not input_file.exists():
     raise FileNotFoundError(
        f"Market data not found: {input_file}. "
        "Run data.py first."
    )

    data = pd.read_csv(input_file)

    # Generate mathematical features
    featured_data = generate_features(data)

    # Save the results
    output_file = project_folder / "outputs" / "feature_data.csv"

    featured_data.to_csv(output_file, index=False)

    # Display results
    print("\nFEATURE GENERATION SUCCESSFUL!")

    print("\nGenerated features:")

    print(featured_data.tail(10))

    print("\nSaved file:", output_file)


if __name__ == "__main__":

    main()
