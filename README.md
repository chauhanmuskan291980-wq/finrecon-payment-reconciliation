
# FinRecon — Payment Reconciliation Engine

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Status](https://img.shields.io/badge/Project-In%20Development-orange)
![License](https://img.shields.io/badge/License-MIT-green)

**A backend-focused payment reconciliation system for ingesting payment gateway reports, validating transactions, detecting duplicates, and generating accurate financial summaries.**

---

## Overview

FinRecon is a payment reconciliation engine designed to process transaction reports received from payment gateways and generate reliable financial summaries.

Payment systems frequently generate transaction reports containing successful payments, failed transactions, pending payments, refunds, processing fees, and duplicate records.

Processing these reports manually can introduce inconsistencies, incorrect financial calculations, and difficulties in identifying problematic transactions.

FinRecon addresses this problem through a structured backend processing pipeline that:

- Ingests transaction data from CSV reports.
- Validates CSV structure and required columns.
- Validates individual transaction records.
- Identifies duplicate transaction IDs.
- Preserves invalid records with descriptive validation errors.
- Calculates gross payments, refunds, gateway fees, and net collected amounts.
- Uses integer-based monetary calculations to avoid floating-point precision errors.

The project follows a modular service-oriented architecture, keeping CSV ingestion, validation, duplicate detection, and financial calculations separate.

## Problem Statement

Payment gateway reports are not always clean or consistent.

A transaction report may contain:

- Missing transaction identifiers.
- Invalid transaction dates.
- Negative or non-numeric amounts.
- Unsupported currencies.
- Invalid transaction statuses.
- Refund amounts greater than the original payment.
- Negative processing fees.
- Duplicate transaction records.

A reconciliation system must identify these issues without silently discarding the original transaction information.

FinRecon introduces a validation and reconciliation workflow to ensure that only eligible transactions contribute to financial calculations while problematic records remain available for inspection and auditing.

## Architecture

The application is designed around independent backend services.

```text
                   Payment Gateway CSV
                           |
                           v
                    CSV Ingestion
                           |
                           v
                    Header Validation
                           |
                           v
                 Transaction Validation
                           |
                           v
                  Duplicate Detection
                           |
                           v
                 Processed Transactions
                           |
                           v
                Financial Reconciliation
                           |
                           v
                  Reconciliation Report
```

Each service has a separate responsibility, making the system easier to maintain, test, and extend.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core backend implementation |
| FastAPI | API framework |
| CSV module | Transaction report ingestion |
| Pytest | Automated testing |
| HTTPX | API testing |
| PostgreSQL | Planned persistent storage |
| Docker | Planned containerization |
| Git & GitHub | Version control |

## Project Structure

```text
finrecon-payment-reconciliation/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── api/
│   │   └── __init__.py
│   │
│   ├── database/
│   │   └── __init__.py
│   │
│   ├── models/
│   │   └── __init__.py
│   │
│   ├── schemas/
│   │   └── __init__.py
│   │
│   └── services/
│       ├── __init__.py
│       ├── csv_parser.py
│       ├── transaction_validator.py
│       ├── duplicate_detector.py
│       └── reconciliation.py
│
├── docs/
│   └── requirements.md
│
├── sample_data/
│   └── payments.csv
│
├── tests/
│   └── test_health.py
│
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Core Processing Components

### 1. CSV Ingestion

**Module:** `app/services/csv_parser.py`

Responsible for reading payment gateway CSV reports using Python's `csv.DictReader`.

Responsibilities:

- Read transaction records.
- Extract CSV headers.
- Validate required columns before processing.
- Convert CSV rows into dictionaries.
- Pass transaction records to validation services.

### 2. Header Validation

**Module:** `app/services/csv_parser.py`

Ensures that incoming CSV files contain all mandatory columns.

Required columns:

```python
REQUIRED_COLUMNS = {
    "transaction_id",
    "transaction_date",
    "amount",
    "currency",
    "status",
    "refund_amount",
    "fee"
}
```

Missing required columns cause a descriptive `ValueError`, preventing structurally invalid reports from entering the processing pipeline.

### 3. Transaction Validation

**Module:** `app/services/transaction_validator.py`

Validates individual transaction records.

| Field | Validation rule |
|---|---|
| transaction_id | Must not be empty |
| transaction_date | Must follow YYYY-MM-DD and cannot be in the future |
| amount | Must be a positive integer |
| currency | Initially supports INR |
| status | Must be SUCCESS, PENDING, or FAILED |
| refund_amount | Must be non-negative and cannot exceed amount |
| fee | Must be a non-negative integer |

The validator collects multiple errors for each transaction instead of stopping after the first failure.

Example:

```python
{
    "transaction_id": "TXN001",
    "amount": "-500",
    "currency": "USD"
}
```

Possible validation errors:

```python
[
    "Amount must be greater than zero",
    "Unsupported currency"
]
```

Invalid transactions are preserved with their associated errors.

### 4. Duplicate Detection

**Module:** `app/services/duplicate_detector.py`

Identifies duplicate transaction identifiers using a Python set.

Business rule:

- The first occurrence of a transaction ID is retained.
- Subsequent occurrences are flagged as duplicates.
- Duplicate records remain visible in processing results.
- Duplicate records are excluded from financial calculations.

Example:

```text
TXN001 → Accepted
TXN002 → Accepted
TXN001 → Duplicate
TXN003 → Accepted
```

### 5. Financial Reconciliation

**Module:** `app/services/reconciliation.py`

Calculates financial summaries using validated, non-duplicate successful transactions.

Financial metrics:

- Successful transaction count.
- Gross successful payment amount.
- Total refund amount.
- Total payment gateway fees.
- Net collected amount.

**Financial calculation:**

```text
Net Collected Amount =
    Gross Successful Payments
    - Total Refunds
    - Total Gateway Fees
```

Monetary values are stored and calculated as integer paise rather than floating-point rupees.

For example:

```text
₹1,000 = 100000 paise
₹100   = 10000 paise
```

This avoids floating-point precision problems in financial calculations.

## Business Rules

The initial reconciliation model follows these rules:

| Condition | Processing behavior |
|---|---|
| SUCCESS | Eligible for financial calculations |
| FAILED | Excluded from financial calculations |
| PENDING | Excluded from financial calculations |
| Duplicate transaction | Flagged and excluded |
| Invalid transaction | Preserved and excluded |
| Refund greater than payment | Flagged as invalid |
| Negative amount | Flagged as invalid |
| Unsupported currency | Flagged as invalid |

Only valid, non-duplicate SUCCESS transactions contribute to the initial reconciliation summary.

> **Note:** This is an initial reconciliation model. Actual settlement accounting may require additional gateway-specific rules, including fee treatment, partial refunds, chargebacks, and settlement adjustments.

## Sample Input

File: `sample_data/payments.csv`

```csv
transaction_id,transaction_date,amount,currency,status,refund_amount,fee
TXN001,2026-12-16,100000,INR,SUCCESS,0,2000
TXN002,2026-12-16,50000,INR,FAILED,0,0
TXN003,2026-12-16,75000,INR,SUCCESS,10000,1500
TXN004,2026-12-16,20000,INR,PENDING,0,0
TXN005,2026-12-16,30000,INR,SUCCESS,0,600
```

All monetary values are represented in paise.

## Reconciliation Example

For the sample input:

| Metric | Value |
|---|---:|
| Successful transactions | 3 |
| Gross successful payments | ₹2,050 |
| Total refunds | ₹100 |
| Total gateway fees | ₹41 |
| Net collected amount | ₹1,909 |

Calculation:

```text
Gross Amount  = 100000 + 75000 + 30000
              = 205000 paise

Refunds       = 10000 paise

Fees          = 2000 + 1500 + 600
              = 4100 paise

Net Amount    = 205000 - 10000 - 4100
              = 190900 paise

Net Amount    = ₹1,909
```

## Getting Started

### Prerequisites

- Python 3.11 or later.
- Git.
- Visual Studio Code or another Python IDE.
- PowerShell, Command Prompt, or a Unix-based terminal.

### 1. Clone the repository

```bash
git clone https://github.com/chauhanmuskan291980-wq/finrecon-payment-reconciliation.git

cd finrecon-payment-reconciliation
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run CSV processing

From the project root:

```bash
python -m app.services.csv_parser
```

### 5. Run the reconciliation engine

```bash
python -m app.services.reconciliation
```

### 6. Run the FastAPI application

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

## Testing

The project uses Pytest for automated testing.

Run the complete test suite from the project root:

```bash
pytest -v
```

Test coverage will include:

- API health checks.
- CSV header validation.
- Transaction validation.
- Duplicate transaction detection.
- Financial reconciliation calculations.
- Invalid transaction handling.
- Edge cases and malformed input.

Additional automated tests will be added as the implementation progresses.

## Engineering Design Decisions

### Integer-Based Financial Arithmetic

Financial calculations use integer paise to avoid floating-point precision errors.

### Separation of Responsibilities

CSV parsing, transaction validation, duplicate detection, and reconciliation are implemented as independent services.

### Preserve Invalid Records

Invalid records are not silently discarded. They remain available with descriptive validation errors.

### Deterministic Duplicate Handling

The first occurrence of a transaction ID is accepted, while subsequent occurrences are flagged.

### Explicit Business Rules

Financial calculations operate only on records that pass validation and duplicate checks.

## Development Roadmap

The project is being developed incrementally.

- [x] FastAPI application initialization.
- [x] Health-check endpoint.
- [x] CSV transaction ingestion.
- [x] Required header validation.
- [x] Individual transaction validation.
- [x] Duplicate transaction detection.
- [x] Initial financial reconciliation calculations.
- [ ] Automated service-level tests.
- [ ] PostgreSQL database integration.
- [ ] Database models and transaction persistence.
- [ ] REST API for CSV uploads.
- [ ] Reconciliation report endpoints.
- [ ] Structured logging and exception handling.
- [ ] Docker containerization.
- [ ] CI/CD pipeline.
- [ ] Deployment and monitoring.

## Future Enhancements

Potential extensions include:

- Multiple payment gateway integrations.
- Gateway-to-internal-ledger reconciliation.
- Partial and multiple refund handling.
- Chargeback and settlement adjustment processing.
- Idempotent CSV import operations.
- Batch processing for large transaction files.
- Audit trails for reconciliation decisions.
- Reconciliation history and reporting.
- Monitoring and operational metrics.

## Contributing

Contributions, suggestions, and improvements are welcome.

For significant changes, open an issue first to discuss the proposed implementation.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

**FinRecon — Building reliable financial reconciliation through clean backend engineering, explicit business rules, and accurate monetary calculations.**
