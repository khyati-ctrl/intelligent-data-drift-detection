import os
import pandas as pd


def validate_transactions(df, valid_accounts):
    """
    Apply data-quality validation rules to transaction records.

    Parameters:
        df: DataFrame containing transaction records.
        valid_accounts: Set of valid account IDs.

    Returns:
        DataFrame containing detected data-quality issues.
    """

    issues = []

    # Required fields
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
                "column": column,
                "category": "DATA_QUALITY",
                "detection_method": "RULE_BASED_VALIDATION"
            })

    # Rule 2: Negative transaction amounts
    invalid_rows = df[df["amount"] < 0]

    for _, row in invalid_rows.iterrows():
        issues.append({
            "record_id": row["record_id"],
            "issue_type": "NEGATIVE_AMOUNT",
            "column": "amount",
            "category": "DATA_QUALITY",
            "detection_method": "RULE_BASED_VALIDATION"
        })

    # Rule 3: Invalid transaction types
    valid_types = [
        "CASH_IN",
        "CASH_OUT",
        "DEBIT",
        "PAYMENT",
        "TRANSFER"
    ]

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
            "column": "type",
            "category": "DATA_QUALITY",
            "detection_method": "RULE_BASED_VALIDATION"
        })

    # Rule 4: Duplicate transaction IDs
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
            "column": "transaction_id",
            "category": "DATA_QUALITY",
            "detection_method": "RULE_BASED_VALIDATION"
        })

    # Rule 5: Invalid account references

    # Check sender accounts
    invalid_senders = df[
        df["nameOrig"].notna()
        & ~df["nameOrig"].isin(valid_accounts)
    ]

    for _, row in invalid_senders.iterrows():
        issues.append({
            "record_id": row["record_id"],
            "issue_type": "INVALID_SENDER_ACCOUNT",
            "column": "nameOrig",
            "category": "DATA_QUALITY",
            "detection_method": "RULE_BASED_VALIDATION"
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
            "column": "nameDest",
            "category": "DATA_QUALITY",
            "detection_method": "RULE_BASED_VALIDATION"
        })

    return pd.DataFrame(
        issues,
        columns=[
            "record_id",
            "issue_type",
            "column",
            "category",
            "detection_method"
        ]
    )


# Run the validation when this file is executed directly
if __name__ == "__main__":

    # Load prepared combined dataset
    df = pd.read_csv(
        "data/generated/combined_transactions.csv"
    )

    # Load valid account references
    accounts_df = pd.read_csv(
        "data/generated/accounts.csv"
    )

    valid_accounts = set(accounts_df["account_id"])

    # Run validation
    issues_df = validate_transactions(df, valid_accounts)

    # Create reports folder if it doesn't exist
    os.makedirs("reports", exist_ok=True)

    # Display summary
    print("\nDATA QUALITY VALIDATION SUMMARY")

    if not issues_df.empty:
        print(issues_df["issue_type"].value_counts())
    else:
        print("No validation issues found.")

    # Save report
    issues_df.to_csv(
        "reports/data_quality_report.csv",
        index=False
    )

    print("\nTotal validation issues:", len(issues_df))
    print("Report saved successfully!")