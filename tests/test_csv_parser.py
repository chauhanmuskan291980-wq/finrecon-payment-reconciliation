
import pytest
from app.services.csv_parser import validate_headers, read_transactions


def test_valid_csv_headers():
    headers = [
        "transaction_id",
        "transaction_date",
        "amount",
        "currency",
        "status",
        "refund_amount",
        "fee"
    ]

    assert validate_headers(headers) is None


def test_missing_csv_headers():
    headers = [
        "transaction_id",
        "amount",
        "currency"
    ]

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_headers(headers)


def test_empty_csv_headers():
    with pytest.raises(ValueError, match="CSV file is empty"):
        validate_headers(None)


def test_read_transactions_from_csv(tmp_path):
    csv_content = (
        "transaction_id,transaction_date,amount,currency,status,refund_amount,fee\n"
        "TXN001,2026-12-16,100000,INR,SUCCESS,0,2000\n"
        "TXN002,2026-12-16,50000,INR,FAILED,0,0\n"
    )

    csv_file = tmp_path / "payments.csv"
    csv_file.write_text(csv_content, encoding="utf-8")

    transactions = read_transactions(str(csv_file))

    assert len(transactions) == 2
    assert transactions[0]["transaction"]["transaction_id"] == "TXN001"
    assert transactions[1]["transaction"]["transaction_id"] == "TXN002"
    assert transactions[0]["errors"] == []
