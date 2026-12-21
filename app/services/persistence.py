
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.reconciliation_run import ReconciliationRun
from app.models.transaction import Transaction


def parse_integer(value):
    if value is None or value == "":
        return None

    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def parse_date(value):
    if not value:
        return None

    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def save_reconciliation(
    db: Session,
    file_name: str,
    transactions: list,
    report: dict
):
    try:
        # Create the reconciliation summary
        run = ReconciliationRun(
            file_name=file_name,
            status="COMPLETED",
            total_transactions=len(transactions),
            successful_count=report["successful_transactions"],
            gross_amount=report["gross_amount"],
            total_refunds=report["total_refunds"],
            total_fees=report["total_fees"],
            net_amount=report["net_amount"]
        )

        db.add(run)
        db.flush()

        # Prepare individual transaction records
        transaction_records = []

        for item in transactions:
            data = item["transaction"]
            errors = item["errors"]

            is_duplicate = any(
                "Duplicate transaction ID" in error
                for error in errors
            )

            record = Transaction(
                reconciliation_run_id=run.id,
                transaction_id=data.get("transaction_id") or None,
                transaction_date=parse_date(
                    data.get("transaction_date")
                ),
                amount=parse_integer(data.get("amount")),
                currency=data.get("currency") or None,
                status=data.get("status") or None,
                refund_amount=parse_integer(
                    data.get("refund_amount")
                ),
                fee=parse_integer(data.get("fee")),
                is_duplicate=is_duplicate,
                is_valid=len(errors) == 0,
                errors=errors,
                raw_data=data
            )

            transaction_records.append(record)

        db.add_all(transaction_records)

        # Save everything together
        db.commit()
        db.refresh(run)

        return run

    except Exception:
        db.rollback()
        raise
