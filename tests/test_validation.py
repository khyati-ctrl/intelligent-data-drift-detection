import pandas as pd

from src.validation import validate_transactions


def create_sample_data():
    return pd.DataFrame({
        "record_id": [
            "REC001",
            "REC002",
            "REC003",
            "REC004",
            "REC005"
        ],
        "transaction_id": [
            "TXN001",
            "TXN002",
            "TXN003",
            "TXN004",
            "TXN004"
        ],
        "step": [1, 2, 3, 4, 5],
        "type": [
            "PAYMENT",
            "TRANSFER",
            "CASH_OUT",
            "PAYMENT",
            "PAYMENT"
        ],
        "amount": [
            1000,
            -500,
            2000,
            3000,
            4000
        ],
        "nameOrig": [
            "ACC001",
            "ACC002",
            "ACC003",
            "ACC004",
            "ACC005"
        ],
        "nameDest": [
            "ACC002",
            "ACC003",
            "ACC004",
            "ACC005",
            "ACC001"
        ]
    })


def test_missing_values():
    df = create_sample_data()
    df.loc[0, "amount"] = None

    issues = validate_transactions(
        df,
        {"ACC001", "ACC002", "ACC003", "ACC004", "ACC005"}
    )

    assert (
        (issues["record_id"] == "REC001")
        & (issues["issue_type"] == "MISSING_VALUE")
        & (issues["column"] == "amount")
    ).any()


def test_duplicate_transactions():
    df = create_sample_data()

    issues = validate_transactions(
        df,
        {"ACC001", "ACC002", "ACC003", "ACC004", "ACC005"}
    )

    duplicates = issues[
        issues["issue_type"] == "DUPLICATE_TRANSACTION_ID"
    ]

    assert len(duplicates) == 2


def test_negative_amounts():
    df = create_sample_data()

    issues = validate_transactions(
        df,
        {"ACC001", "ACC002", "ACC003", "ACC004", "ACC005"}
    )

    negative_issues = issues[
        issues["issue_type"] == "NEGATIVE_AMOUNT"
    ]

    assert len(negative_issues) == 1
    assert negative_issues.iloc[0]["record_id"] == "REC002"


def test_invalid_transaction_type():
    df = create_sample_data()
    df.loc[0, "type"] = "UNKNOWN_TYPE"

    issues = validate_transactions(
        df,
        {"ACC001", "ACC002", "ACC003", "ACC004", "ACC005"}
    )

    assert (
        (issues["record_id"] == "REC001")
        & (issues["issue_type"] == "INVALID_TRANSACTION_TYPE")
    ).any()