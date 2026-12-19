
from app.services.csv_parser import read_transactions
from app.services.reconciliation import calculate_reconciliation


def test_complete_reconciliation_pipeline(tmp_path):
    csv_content = (
        "transaction_id,transaction_date,amount,currency,status,refund_amount,fee\n"
        "TXN001,2026-12-16,100000,INR,SUCCESS,0,2000\n"
        "TXN002,2026-12-16,50000,INR,FAILED,0,0\n"
        "TXN003,2026-12-16,75000,INR,SUCCESS,10000,1500\n"
        "TXN005,2026-12-16,30000,INR,SUCCESS,0,600\n"
        "TXN001,2026-12-16,100000,INR,SUCCESS,0,2000\n"
        "TXN006,2026-12-16,5000,INR,SUCCESS,6000,0\n"
    )

    csv_file = tmp_path / "payments.csv"
    csv_file.write_text(csv_content, encoding="utf-8")

    transactions = read_transactions(str(csv_file))

    report = calculate_reconciliation(transactions)

    assert report == {
        "successful_transactions": 3,
        "gross_amount": 205000,
        "total_refunds": 10000,
        "total_fees": 4100,
        "net_amount": 190900
    }
