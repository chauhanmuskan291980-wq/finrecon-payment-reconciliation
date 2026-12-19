
def calculate_reconciliation(transactions):
    gross_amount = 0
    total_refunds = 0
    total_fees = 0
    successful_count = 0

    for item in transactions:
        transaction = item["transaction"]
        errors = item["errors"]

        if errors:
            continue

        if transaction["status"] != "SUCCESS":
            continue

        amount = int(transaction["amount"])
        refund = int(transaction["refund_amount"])
        fee = int(transaction["fee"])

        gross_amount += amount
        total_refunds += refund
        total_fees += fee
        successful_count += 1

    net_amount = gross_amount - total_refunds - total_fees

    return {
        "successful_transactions": successful_count,
        "gross_amount": gross_amount,
        "total_refunds": total_refunds,
        "total_fees": total_fees,
        "net_amount": net_amount
    }


if __name__ == "__main__":
    from app.services.csv_parser import read_transactions

    transactions = read_transactions("sample_data/payments.csv")
    report = calculate_reconciliation(transactions)

    print(report)
