
import pandas as pd

# Load original and generated datasets
original_df = pd.read_csv("data/raw/Synthetic Dataset.csv")
generated_df = pd.read_csv(
    "data/generated/generated_transactions.csv"
)

# Assign internal record IDs to original records
original_df["record_id"] = [
    f"REC_ORIG_{i:05d}"
    for i in range(1, len(original_df) + 1)
]

# Original records do not have transaction IDs.
original_df["transaction_id"] = pd.NA

# Combine both datasets
combined_df = pd.concat(
    [original_df, generated_df],
    ignore_index=True
)

# Save prepared combined dataset
combined_df.to_csv(
    "data/generated/combined_transactions.csv",
    index=False
)

print("Combined dataset prepared successfully!")
print("Shape:", combined_df.shape)

print("\nMissing identifiers:")
print(combined_df[["record_id", "transaction_id"]].isnull().sum())

print("\nUnique record IDs:", combined_df["record_id"].nunique())
