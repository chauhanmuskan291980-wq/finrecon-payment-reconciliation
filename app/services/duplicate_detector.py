def detect_duplicates(transactions):
    seen_transaction_ids = set()
    results = []

    for item in transactions:
        transaction = item['transaction']
        errors = item["errors"].copy()

        transaction_id = transaction.get("transaction_id")
        if not transaction_id:
            pass
        elif(transaction_id not in seen_transaction_ids):
            seen_transaction_ids.add(transaction_id)
        else:
            errors.append(f"{transaction_id}: Duplicate transaction ID")

        results.append({
            "transaction": transaction,
            "errors": errors
        })

    return results


if __name__ == "__main__":
    sample = [
        {"transaction": {"transaction_id": "TXN001"}, "errors": []},
        {"transaction": {"transaction_id": "TXN002"}, "errors": []},
        {"transaction": {"transaction_id": "TXN001"}, "errors": []}
    ]

    print(detect_duplicates(sample))