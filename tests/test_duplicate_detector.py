
from app.services.duplicate_detector import detect_duplicates


def test_duplicate_transaction_is_flagged():
    transactions = [
        {
            "transaction": {"transaction_id": "TXN001"},
            "errors": []
        },
        {
            "transaction": {"transaction_id": "TXN001"},
            "errors": []
        }
    ]

    result = detect_duplicates(transactions)

    # First occurrence should be accepted
    assert result[0]["errors"] == []

    # Second occurrence should be flagged
    assert "TXN001: Duplicate transaction ID" in result[1]["errors"]


def test_unique_transactions_are_not_flagged():
    transactions = [
        {
            "transaction": {"transaction_id": "TXN001"},
            "errors": []
        },
        {
            "transaction": {"transaction_id": "TXN002"},
            "errors": []
        }
    ]

    result = detect_duplicates(transactions)

    assert result[0]["errors"] == []
    assert result[1]["errors"] == []


def test_existing_errors_are_preserved():
    transactions = [
        {
            "transaction": {"transaction_id": "TXN001"},
            "errors": ["Invalid amount"]
        }
    ]

    result = detect_duplicates(transactions)

    assert "Invalid amount" in result[0]["errors"]
