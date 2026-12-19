import os
import pandas as pd

from validation import validate_transactions
from anomaly_detection import detect_iqr_outliers


# Load datasets
combined_df = pd.read_csv(
    "data/generated/combined_transactions.csv"
)

generated_df = pd.read_csv(
    "data/generated/generated_transactions.csv"
)

accounts_df = pd.read_csv(
    "data/generated/accounts.csv"
)

valid_accounts = set(accounts_df["account_id"])


# Part 1: Data quality validation
quality_issues = validate_transactions(
    combined_df,
    valid_accounts
)


# Part 2: Statistical anomaly detection
outliers, lower_bound, upper_bound = detect_iqr_outliers(
    generated_df
)

# Create a separate statistical anomaly report
anomaly_issues = pd.DataFrame({
    "record_id": outliers["record_id"],
    "issue_type": "STATISTICAL_OUTLIER",
    "column": "amount",
    "category": "STATISTICAL_ANOMALY",
    "detection_method": "IQR"
})


# Part 3: Combine both reports
combined_report = pd.concat(
    [quality_issues, anomaly_issues],
    ignore_index=True
)


# Create reports folder if necessary
os.makedirs("reports", exist_ok=True)


# Save combined report
combined_report.to_csv(
    "reports/combined_detection_report.csv",
    index=False
)


# Display summary
print("\nCOMBINED DETECTION REPORT")

print("\nData quality issues:")
print(
    quality_issues["issue_type"].value_counts()
)

print("\nStatistical anomalies:")
print(
    anomaly_issues["issue_type"].value_counts()
)

print("\nIQR lower bound:", lower_bound)
print("IQR upper bound:", upper_bound)

print("\nTotal data quality findings:", len(quality_issues))
print("Total statistical anomalies:", len(anomaly_issues))
print("Total detection findings:", len(combined_report))

print("\nReport saved:")
print("reports/combined_detection_report.csv")