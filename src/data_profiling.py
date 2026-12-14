
import pandas as pd

# Load the original and generated datasets
original_df = pd.read_csv("data/raw/Synthetic Dataset.csv")
generated_df = pd.read_csv("data/generated/generated_transactions.csv")


def profile_dataset(df, dataset_name):
    print("\n" + "=" * 50)
    print(f"DATA PROFILE: {dataset_name}")
    print("=" * 50)

    # 1. Dataset dimensions
    print("\n1. Dataset Shape:")
    print(df.shape)

    # 2. Column names and data types
    print("\n2. Column Names and Data Types:")
    print(df.dtypes)

    # 3. Missing values
    print("\n3. Missing Values:")
    print(df.isnull().sum())

    # 4. Duplicate rows
    print("\n4. Duplicate Rows:")
    print(df.duplicated().sum())

    # 5. Transaction type distribution
    if "type" in df.columns:
        print("\n5. Transaction Type Distribution:")
        print(df["type"].value_counts(dropna=False))

    # 6. Amount statistics
    if "amount" in df.columns:
        print("\n6. Transaction Amount Statistics:")
        print(df["amount"].describe())

        print("\nMedian Amount:")
        print(df["amount"].median())


# Profile both datasets
profile_dataset(original_df, "Original Dataset")
profile_dataset(generated_df, "Generated Dataset")
