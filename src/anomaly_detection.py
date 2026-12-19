import pandas as pd


def detect_iqr_outliers(df, column="amount"):
    """
    Detect statistical outliers using the IQR method.

    Returns:
        outliers: DataFrame containing outlier records.
        lower_bound: Calculated lower threshold.
        upper_bound: Calculated upper threshold.
    """

    amounts = df[column].dropna()

    q1 = amounts.quantile(0.25)
    q3 = amounts.quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    outliers = df[
        df[column].notna()
        & (
            (df[column] < lower_bound)
            | (df[column] > upper_bound)
        )
    ]

    return outliers, lower_bound, upper_bound


if __name__ == "__main__":

    df = pd.read_csv(
        "data/generated/generated_transactions.csv"
    )

    outliers, lower_bound, upper_bound = detect_iqr_outliers(df)

    print("IQR ANOMALY DETECTION RESULTS")
    print("\nLower Bound:", lower_bound)
    print("Upper Bound:", upper_bound)

    print("\nNumber of statistical outliers:", len(outliers))

    print("\nDetected outliers:")

    print(
        outliers[
            ["record_id", "type", "amount"]
        ].sort_values(
            by="amount",
            ascending=False
        ).to_string(index=False)
    )