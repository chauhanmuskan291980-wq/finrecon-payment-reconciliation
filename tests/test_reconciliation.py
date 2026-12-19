

from app.services.reconciliation import calculate_reconciliation
def test_calculate_reconciliation():
    transactions = [
        {
            "transaction": {
                "transaction_id": "TXN001",
                "amount": "100000",
                "status": "SUCCESS",
                "refund_amount": "0",
                "fee": "2000"
            },
            "errors": []
        },
        {
            "transaction": {
                "transaction_id": "TXN002",
                "amount": "50000",
                "status": "FAILED",
                "refund_amount": "0",
                "fee": "0"
            },
            "errors": []
        },
        {
            "transaction": {
                "transaction_id": "TXN003",
                "amount": "75000",
                "status": "SUCCESS",
                "refund_amount": "10000",
                "fee": "1500"
            },
            "errors": []
        },
        {
            "transaction": {
                "transaction_id": "TXN004",
                "amount": "30000",
                "status": "SUCCESS",
                "refund_amount": "0",
                "fee": "600"
            },
            "errors": []
        },
        {
            "transaction": {
                "transaction_id": "TXN005",
                "amount": "100000",
                "status": "SUCCESS",
                "refund_amount": "0",
                "fee": "2000"
            },
            "errors": ["Duplicate transaction ID"]
        }
    ]

    result = calculate_reconciliation(transactions)

    assert result == {
        "successful_transactions": 3,
        "gross_amount": 205000,
        "total_refunds": 10000,
        "total_fees": 4100,
        "net_amount": 190900
    }
