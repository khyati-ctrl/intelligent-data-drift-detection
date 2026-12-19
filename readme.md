# Intelligent Data Drift Detection and Data Quality Monitoring

## Project Overview

This project focuses on detecting data-quality issues and unusual transaction patterns in a synthetic banking transaction dataset using Python.

The objective is to monitor transaction data, identify invalid or missing records, detect duplicate transactions, and flag statistically unusual transaction amounts.

The project uses **Pandas, NumPy, Matplotlib, and pytest** to perform data exploration, validation, statistical anomaly detection, visualisation, and automated testing.

## Objectives

- Understand and explore the transaction dataset.
- Identify missing, invalid, and duplicate records.
- Implement rule-based data-quality validation.
- Explore transaction amount distributions using descriptive statistics and visualisation.
- Detect statistical outliers using the Interquartile Range (IQR) method.
- Write automated tests using pytest.
- Generate CSV reports containing detected issues and anomalies.

## Dataset Description

The project uses a synthetic banking transaction dataset containing 1,000 original transaction records.

The dataset includes the following columns:

| Column | Description |
|---|---|
| `step` | Time unit; one step represents one hour |
| `type` | Transaction type |
| `amount` | Transaction amount in local currency |
| `nameOrig` | Account initiating the transaction |
| `oldbalanceOrg` | Originator's balance before the transaction |
| `newbalanceOrig` | Originator's balance after the transaction |
| `nameDest` | Recipient account |
| `oldbalanceDest` | Recipient's balance before the transaction |
| `newbalanceDest` | Recipient's balance after the transaction |
| `isFraud` | Fraud label provided in the simulation |
| `isFlaggedFraud` | Business-model flag for certain large transfers |

The transaction types include CASH-IN, CASH-OUT, DEBIT, PAYMENT, and TRANSFER.

### Dataset Limitations and Synthetic Data Generation

The original dataset does not contain a transaction ID, and a separate `accounts.csv` reference file was not provided.

To test additional validation scenarios, synthetic transaction records and a synthetic account reference dataset were generated.

The generated data includes examples of:

- Missing required values.
- Duplicate transaction IDs.
- Negative transaction amounts.
- Invalid transaction types.
- Invalid account references.
- Unusually high transaction amounts.
- Unusual transaction times.
- High transaction frequency.
- Balance inconsistencies.

An internal `record_id` is assigned to each record to support tracking. Synthetic `transaction_id` values are introduced for duplicate detection testing.

The original dataset is preserved separately from the generated data.

## Project Structure

```text
intelligent-data-drift-detection/
│
├── data/
│   ├── raw/
│   │   └── Synthetic Dataset.csv
│   │
│   └── generated/
│       ├── accounts.csv
│       ├── combined_transactions.csv
│       ├── generated_transactions.csv
│       └── ground_truth.csv
│
├── reports/
│   ├── combined_detection_report.csv
│   └── data_quality_report.csv
│
├── src/
│   ├── generate_data.py
│   ├── prepare_data.py
│   ├── data_profiling.py
│   ├── visualize_data.py
│   ├── validation.py
│   ├── anomaly_detection.py
│   └── generate_detection_report.py
│
├── tests/
│   ├── test_validation.py
│   └── test_anomaly_detection.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Methodology

### 1. Data Exploration and Profiling

Pandas was used to load and inspect the original and generated datasets.

The exploration included:

- Dataset dimensions and column data types.
- Missing-value counts.
- Duplicate-row checks.
- Transaction-type distribution.
- Descriptive statistics for transaction amounts.
- Sorting transactions by highest and lowest amounts.

The original dataset contains no missing values or exact duplicate rows.

The generated dataset contains intentionally introduced data-quality issues for testing.

### 2. Data Quality Validation

Rule-based validation was implemented using Pandas.

The following rules were applied:

| Validation rule | Description |
|---|---|
| Missing values | Checks required transaction fields for missing values |
| Negative amounts | Identifies transactions with amounts below zero |
| Invalid transaction types | Checks transaction types against the accepted list |
| Duplicate transaction IDs | Identifies repeated synthetic transaction IDs |
| Invalid account references | Checks sender and receiver IDs against the account reference dataset |

The validation logic is implemented in `src/validation.py`.

### 3. Statistical Anomaly Detection Using IQR

The Interquartile Range method was used to identify statistically unusual transaction amounts.

The calculation uses:

- Q1: 25th percentile.
- Q3: 75th percentile.
- IQR: Q3 minus Q1.

The outlier thresholds are calculated as:

`Lower Bound = Q1 - 1.5 × IQR`

`Upper Bound = Q3 + 1.5 × IQR`

Transactions outside these thresholds are identified as statistical outliers.

The analysis excludes missing transaction amounts from the quartile calculation.

### 4. Data Visualisation

A histogram was generated to understand the distribution of transaction amounts.

The distribution is right-skewed, with most transaction amounts concentrated at lower values and a smaller group of unusually high values.

This visualisation helped identify patterns before applying statistical anomaly detection.

### 5. Automated Testing

Pytest was used to test the validation and anomaly-detection functions.

The tests cover:

- Missing transaction values.
- Duplicate transaction IDs.
- Negative transaction amounts.
- Invalid transaction types.
- Unusually high transaction amounts detected using IQR.

## Results

### Data Quality Validation

The validation process produced the following results:

| Issue type | Findings |
|---|---:|
| Duplicate transaction IDs | 200 |
| Negative transaction amounts | 100 |
| Missing values | 85 |
| Invalid transaction types | 75 |
| Invalid sender accounts | 75 |
| **Total** | **535** |

### IQR Anomaly Detection

The IQR method produced the following thresholds:

| Measure | Value |
|---|---:|
| Q1 | 2,591.73 |
| Q3 | 8,379.94 |
| IQR | 5,788.20 |
| Lower bound | -6,090.57 |
| Upper bound | 17,062.24 |
| **Statistical outliers detected** | **139** |

The detected outliers include unusually high transaction amounts and some unusually low negative amounts.

### Combined Detection Report

The project generates:

`reports/combined_detection_report.csv`

The report contains:

- `record_id`
- `issue_type`
- `column`
- `category`
- `detection_method`

Two detection categories are maintained:

- `DATA_QUALITY`: Issues identified through rule-based validation.
- `STATISTICAL_ANOMALY`: Unusual values identified through IQR.

The report contains 535 data-quality findings and 139 statistical anomaly findings, giving 674 total detection findings.

These are findings, not necessarily 674 unique transaction records, because one record can be detected by more than one method.

## Installation and Usage

### Requirements

- Python 3
- Pandas
- NumPy
- Matplotlib
- Pytest

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

### Run the Project

Run the scripts from the project root directory.

Generate synthetic data:

```bash
python src/generate_data.py
```

Prepare the combined dataset:

```bash
python src/prepare_data.py
```

Explore the datasets:

```bash
python src/data_profiling.py
```

Visualise transaction amounts:

```bash
python src/visualize_data.py
```

Run data-quality validation:

```bash
python src/validation.py
```

Run statistical anomaly detection:

```bash
python src/anomaly_detection.py
```

Generate the combined detection report:

```bash
python src/generate_detection_report.py
```

Run automated tests:

```bash
python -m pytest -v
```

## Key Distinction: Data Quality vs Statistical Anomalies

Data-quality validation identifies records that violate defined rules, such as missing values, negative amounts, and invalid account references.

Statistical anomaly detection identifies values that are unusual compared with the overall data distribution.

A statistical outlier is not automatically an invalid transaction. A transaction can be statistically unusual while still being valid according to business rules.

Both approaches are therefore maintained separately in the combined report.

## Technologies Used

- **Python** – Core programming language.
- **Pandas** – Data loading, exploration, and validation.
- **NumPy** – Synthetic data generation.
- **Matplotlib** – Data visualisation.
- **Pytest** – Automated testing.
- **Git and GitHub** – Version control and project management.

## Future Improvements

- Monitor changes in data-quality failure rates over time.
- Add more statistical anomaly-detection techniques.
- Introduce date-based transaction monitoring when actual timestamps are available.
- Extend automated tests to cover additional validation rules.
- Explore data drift monitoring across different transaction periods.

## Conclusion

This project demonstrates a practical approach to data-quality monitoring and statistical anomaly detection using Python.

It combines rule-based validation, exploratory data analysis, IQR-based outlier detection, automated testing, and CSV reporting.

The project also highlights the importance of distinguishing invalid data from statistically unusual but potentially valid transactions.