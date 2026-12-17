
import csv

REQUIRED_COLUMNS = {
    "transaction_id",
    "transaction_date",
    "amount",
    "currency",
    "status",
    "refund_amount",
    "fee"
}


def read_transactions(file_path):
    transactions = []

    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        validate_headers(reader.fieldnames)

        for row in reader:
            transactions.append(row)

    return transactions




def validate_headers(headers):
    if not headers:
        raise ValueError("CSV file is empty or headers are missing.")

    missing_columns = REQUIRED_COLUMNS - set(headers)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing_columns))}"
        )
 



if __name__ == "__main__":
    result = read_transactions("../../sample_data/payments.csv")
    headers = [
    "transaction_id",
    "transaction_date",
    "amount",
    "currency",
    "status",
]

    validate_headers(headers)
    print("Headers are valid!")
