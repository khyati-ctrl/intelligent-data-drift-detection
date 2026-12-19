import pandas as pd

from src.anomaly_detection import detect_iqr_outliers


def test_detects_unusual_transaction_amounts():

    df = pd.DataFrame({
        "record_id": [
            "REC001",
            "REC002",
            "REC003",
            "REC004",
            "REC005",
            "REC006"
        ],
        "amount": [
            100,
            110,
            120,
            130,
            140,
            10000
        ]
    })

    outliers, lower_bound, upper_bound = detect_iqr_outliers(df)

    assert len(outliers) == 1

    assert outliers.iloc[0]["record_id"] == "REC006"

    assert outliers.iloc[0]["amount"] == 10000

    assert 10000 > upper_bound