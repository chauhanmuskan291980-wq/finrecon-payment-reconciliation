from app.services.transaction_validator import validate_transaction

def test_valid_transaction():
    transaction = {
        "transaction_id":"TXN001",
        "transaction_date":"2026-12-16",
        "amount":"100000",
        "currency":"INR",
        "status":"SUCCESS",
        "refund_amount":"0",
        "fee":"2000"
    }

    assert validate_transaction(transaction=transaction) == []


def test_negative_amount():
    transaction = {
        "transaction_id": "TXN002",
        "transaction_date": "2026-12-16",
        "amount": "-500",
        "currency": "INR",
        "status": "SUCCESS",
        "refund_amount": "0",
        "fee": "0"
    }

    errors = validate_transaction(transaction=transaction)  
    assert "Amount must be greater than zero" in errors

def test_refund_greater_than_amount():
    transaction = {
            "transaction_id": "TXN003",
            "transaction_date": "2026-12-16",
            "amount": "1000",
            "currency": "INR",
            "status": "SUCCESS",
            "refund_amount": "1500",
            "fee": "0"
    }

    errors = validate_transaction(transaction=transaction)
    assert "Refund amount cannot exceed transaction amount" in errors


def test_unsupported_currency():
    transaction = {
        "transaction_id": "TXN004",
        "transaction_date": "2026-12-16",
        "amount": "1000",
        "currency": "USD",
        "status": "SUCCESS",
        "refund_amount": "0",
        "fee": "0"
    }

    erros = validate_transaction(transaction=transaction)
    assert "Unsupported currency" in erros

