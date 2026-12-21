
from app.database.session import SessionLocal
from app.services.csv_parser import read_transactions
from app.services.reconciliation import calculate_reconciliation
from app.services.persistence import save_reconciliation


def main():
    # Read and process CSV
    transactions = read_transactions("sample_data/payments.csv")

    # Calculate financial summary
    report = calculate_reconciliation(transactions)

    # Save everything into PostgreSQL
    db = SessionLocal()

    try:
        run = save_reconciliation(
            db=db,
            file_name="payments.csv",
            transactions=transactions,
            report=report
        )

        print("Data saved successfully!")
        print("Reconciliation ID:", run.id)
        print("Total transactions:", run.total_transactions)
        print("Net amount:", run.net_amount)

    finally:
        db.close()


if __name__ == "__main__":
    main()
