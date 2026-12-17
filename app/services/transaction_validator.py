
from datetime import date, datetime

SUPPORTED_CURRENCY = {"INR"}
VALID_STATUSES = {"SUCCESS", "PENDING", "FAILED"}


def validate_transaction(transaction):
    errors = []

    # Transaction ID
    transaction_id = transaction.get("transaction_id")
    if not transaction_id or not transaction_id.strip():
        errors.append("Transaction ID is missing")

    # Transaction date
    try:
        transaction_date = datetime.strptime(
            transaction.get("transaction_date", ""),
            "%Y-%m-%d"
        ).date()

        if transaction_date > date.today():
            errors.append("Transaction date cannot be in the future")

    except ValueError:
        errors.append("Invalid transaction date format (expected YYYY-MM-DD)")

    # Amount validation
    try:
        amount = int(transaction.get("amount", ""))
        if amount <= 0:
            errors.append("Amount must be greater than zero")
    except (ValueError, TypeError):
        amount = None
        errors.append("Amount must be a valid integer")

    # Currency
    if transaction.get("currency") not in SUPPORTED_CURRENCY:
        errors.append("Unsupported currency")

    # Status
    if transaction.get("status") not in VALID_STATUSES:
        errors.append("Invalid transaction status")

    # Refund amount
    try:
        refund_amount = int(transaction.get("refund_amount", ""))
        if refund_amount < 0:
            errors.append("Refund amount cannot be negative")
        elif amount is not None and refund_amount > amount:
            errors.append("Refund amount cannot exceed transaction amount")
    except (ValueError, TypeError):
        errors.append("Refund amount must be a valid integer")

    # Fee
    try:
        fee = int(transaction.get("fee", ""))
        if fee < 0:
            errors.append("Fee cannot be negative")
    except (ValueError, TypeError):
        errors.append("Fee must be a valid integer")

    return errors


if __name__ == "__main__":
    transaction = {
        "transaction_id": "",
        "transaction_date": "2026-12-16",
        "amount": "-100000",
        "currency": "USD",
        "status": "UNKNOWs",
        "refund_amount": "0",
        "fee": "2000"
    }

    errors = validate_transaction(transaction)

    print("Valid transaction" if not errors else errors)