import pandas as pd

# Load prepared combined dataset
df = pd.read_csv(
    "data/generated/combined_transactions.csv"
)

issues = []

# Required fields from the original transaction schema
required_columns = [
    "step",
    "type",
    "amount",
    "nameOrig",
    "nameDest"
]

# Rule 1: Missing required values
for column in required_columns:
    invalid_rows = df[df[column].isnull()]

    for _, row in invalid_rows.iterrows():
        issues.append({
            "record_id": row["record_id"],
            "issue_type": "MISSING_VALUE",
            "column": column
        })


# Rule 2: Negative transaction amounts
invalid_rows = df[df["amount"] < 0]

for _, row in invalid_rows.iterrows():
    issues.append({
        "record_id": row["record_id"],
        "issue_type": "NEGATIVE_AMOUNT",
        "column": "amount"
    })



# Rule 3: Check invalid transaction types

valid_types = [
    "CASH_IN",
    "CASH_OUT",
    "DEBIT",
    "PAYMENT",
    "TRANSFER"
]

# Normalize formatting before validation
normalized_types = (
    df["type"]
    .str.upper()
    .str.replace("-", "_", regex=False)
)

invalid_rows = df[~normalized_types.isin(valid_types)]

for _, row in invalid_rows.iterrows():
    issues.append({
        "record_id": row["record_id"],
        "issue_type": "INVALID_TRANSACTION_TYPE",
        "column": "type"
    })


# Rule 4: Duplicate transaction IDs
# Ignore records where transaction_id is unavailable
identified_transactions = df[
    df["transaction_id"].notna()
]

duplicate_rows = identified_transactions[
    identified_transactions.duplicated(
        subset=["transaction_id"],
        keep=False
    )
]

for _, row in duplicate_rows.iterrows():
    issues.append({
        "record_id": row["record_id"],
        "issue_type": "DUPLICATE_TRANSACTION_ID",
        "column": "transaction_id"
    })


# Rule 5: Validate account references

accounts_df = pd.read_csv(
    "data/generated/accounts.csv"
)

# Create a set of valid account IDs
valid_accounts = set(accounts_df["account_id"])

# Check sender accounts
invalid_senders = df[
    df["nameOrig"].notna()
    & ~df["nameOrig"].isin(valid_accounts)
]

for _, row in invalid_senders.iterrows():
    issues.append({
        "record_id": row["record_id"],
        "issue_type": "INVALID_SENDER_ACCOUNT",
        "column": "nameOrig"
    })


# Check receiver accounts
invalid_receivers = df[
    df["nameDest"].notna()
    & ~df["nameDest"].isin(valid_accounts)
]

for _, row in invalid_receivers.iterrows():
    issues.append({
        "record_id": row["record_id"],
        "issue_type": "INVALID_RECEIVER_ACCOUNT",
        "column": "nameDest"
    })


# Create report
issues_df = pd.DataFrame(issues)

# Display summary
print("\nDATA QUALITY VALIDATION SUMMARY")
print(issues_df["issue_type"].value_counts())

# Save report
issues_df.to_csv(
    "reports/data_quality_report.csv",
    index=False
)

print("\nTotal validation issues:", len(issues_df))
print("Report saved successfully!")

