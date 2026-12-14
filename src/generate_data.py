
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# 1. File paths and reproducibility
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "raw" / "Synthetic Dataset.csv"
OUTPUT_DIR = ROOT / "data" / "generated"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Fixed seed means we can reproduce the same generated data.
rng = np.random.default_rng(42)

# --------------------------------------------------
# 2. Load and inspect the original dataset
# --------------------------------------------------

original = pd.read_csv(INPUT_FILE)

required_columns = [
    "step", "type", "amount", "nameOrig",
    "oldbalanceOrg", "newbalanceOrig", "nameDest",
    "oldbalanceDest", "newbalanceDest",
    "isFraud", "isFlaggedFraud"
]

if list(original.columns) != required_columns:
    raise ValueError("The original dataset columns do not match expectations.")

print("Original dataset shape:", original.shape)

transaction_types = [
    "CASH-IN", "CASH-OUT", "DEBIT", "PAYMENT", "TRANSFER"
]

# Existing customer IDs, used as the starting account pool.
existing_accounts = set(original["nameOrig"].dropna())
existing_accounts.update(original["nameDest"].dropna())

# Add synthetic customer accounts for generated transactions.
generated_accounts = [
    f"CUST_GEN_{i:05d}" for i in range(1, 501)
]

valid_accounts = sorted(existing_accounts.union(generated_accounts))

# --------------------------------------------------
# 3. Generate one ordinary transaction
# --------------------------------------------------

def make_transaction(number):

    transaction_type = rng.choice(transaction_types)

    amount = round(float(rng.uniform(1000, 10000)), 2)

    old_origin = round(float(rng.uniform(15000, 100000)), 2)
    old_destination = round(float(rng.uniform(10000, 80000)), 2)

    # CASH-IN increases the originator's balance.
    if transaction_type == "CASH-IN":
        new_origin = old_origin + amount
    else:
        new_origin = old_origin - amount

    # CASH-OUT, DEBIT, PAYMENT and TRANSFER
    # are represented as outgoing transactions here.
    if transaction_type in ["CASH-OUT", "TRANSFER"]:
        new_destination = old_destination + amount
    else:
        new_destination = old_destination

    return {
        "step": int(rng.integers(1, 745)),
        "type": transaction_type,
        "amount": amount,
        "nameOrig": rng.choice(valid_accounts),
        "oldbalanceOrg": old_origin,
        "newbalanceOrig": new_origin,
        "nameDest": rng.choice(valid_accounts),
        "oldbalanceDest": old_destination,
        "newbalanceDest": new_destination,
        "isFraud": 0,
        "isFlaggedFraud": 0,
        "transaction_id": f"TXN_GEN_{number:05d}",
        "record_id": f"REC_GEN_{number:05d}"
    }


# --------------------------------------------------
# 4. Create the 1,000 generated records
# --------------------------------------------------

records = []
ground_truth = []

def add_record(row, issue_type):
    records.append(row)

    if issue_type is not None:
        ground_truth.append({
            "record_id": row["record_id"],
            "transaction_id": row["transaction_id"],
            "issue_type": issue_type
        })


# A. 100 normal transactions
for i in range(1, 101):
    add_record(make_transaction(i), None)


# B. 100 transactions with missing values
for i in range(101, 201):
    row = make_transaction(i)

    missing_column = rng.choice([
        "amount", "nameOrig", "step",
        "oldbalanceOrg", "nameDest"
    ])

    row[missing_column] = np.nan

    add_record(row, "DATA_QUALITY_MISSING_VALUE")


# C. 100 duplicate transactions
# Each duplicate has a new record_id but reuses
# the transaction_id and transaction details.

for i in range(201, 301):
    source = make_transaction(i - 200)
    row = source.copy()

    row["record_id"] = f"REC_GEN_{i:05d}"

    add_record(row, "DATA_QUALITY_DUPLICATE")


# D. 100 negative transaction amounts
for i in range(301, 401):
    row = make_transaction(i)
    row["amount"] = -abs(row["amount"])

    add_record(row, "DATA_QUALITY_NEGATIVE_AMOUNT")


# E. 75 invalid transaction types
for i in range(401, 476):
    row = make_transaction(i)
    row["type"] = "UNKNOWN_TYPE"

    add_record(row, "DATA_QUALITY_INVALID_TYPE")


# F. 75 invalid account references
# These IDs are deliberately absent from the account master.
for i in range(476, 551):
    row = make_transaction(i)
    row["nameOrig"] = f"INVALID_ACCOUNT_{i}"

    add_record(row, "DATA_QUALITY_INVALID_ACCOUNT")


# G. 100 unusually high transaction amounts
for i in range(551, 651):
    row = make_transaction(i)
    row["amount"] = 850000.00

    add_record(row, "STATISTICAL_HIGH_AMOUNT")


# H. 75 inconsistent originator balances
for i in range(651, 726):
    row = make_transaction(i)

    # Deliberately make the balance calculation inconsistent.
    row["newbalanceOrig"] = row["oldbalanceOrg"] + 5000

    add_record(row, "DATA_QUALITY_BALANCE_INCONSISTENCY")


# I. 125 transactions at 2 AM
# step is an hourly unit, so step % 24 = 2 represents 2 AM.
for i in range(726, 851):
    row = make_transaction(i)

    day_number = int(rng.integers(0, 31))
    row["step"] = day_number * 24 + 2

    # Keep step within the 744-hour simulation.
    row["step"] = min(row["step"], 743)

    add_record(row, "STATISTICAL_UNUSUAL_TIME")


# J. 150 transactions by the same account on one day.
# All share the same 24-hour window and originator.
frequency_account = "CUST_GEN_FREQUENCY"
frequency_day_start = 480

for i in range(851, 1001):
    row = make_transaction(i)

    row["nameOrig"] = frequency_account
    row["step"] = frequency_day_start + int(rng.integers(0, 24))

    add_record(row, "STATISTICAL_HIGH_FREQUENCY")


# --------------------------------------------------
# 5. Convert generated records into DataFrames
# --------------------------------------------------

generated = pd.DataFrame(records)
labels = pd.DataFrame(ground_truth)

assert len(generated) == 1000
assert generated["record_id"].is_unique

# --------------------------------------------------
# 6. Create a synthetic account master
# --------------------------------------------------

# This is an artificial reference table for testing
# account-ID validation. It was not supplied originally.

account_master = pd.DataFrame({
    "account_id": valid_accounts
})

account_master = pd.concat([
    account_master,
    pd.DataFrame({"account_id": [frequency_account]})
]).drop_duplicates()

# --------------------------------------------------
# 7. Save outputs
# --------------------------------------------------

generated.to_csv(
    OUTPUT_DIR / "generated_transactions.csv",
    index=False
)

labels.to_csv(
    OUTPUT_DIR / "ground_truth.csv",
    index=False
)

account_master.to_csv(
    OUTPUT_DIR / "accounts.csv",
    index=False
)

combined = pd.concat(
    [original, generated],
    ignore_index=True
)

combined.to_csv(
    OUTPUT_DIR / "combined_transactions.csv",
    index=False
)

# --------------------------------------------------
# 8. Print a generation summary
# --------------------------------------------------

print("\nGenerated dataset shape:", generated.shape)
print("Combined dataset shape:", combined.shape)

print("\nGround-truth issue counts:")
print(labels["issue_type"].value_counts())

print("\nFiles saved successfully:")
print("generated_transactions.csv")
print("ground_truth.csv")
print("accounts.csv")
print("combined_transactions.csv")
