
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services.csv_parser import process_transactions
from app.services.reconciliation import calculate_reconciliation
from app.services.persistence import save_reconciliation

from uuid import UUID

from app.models.reconciliation_run import ReconciliationRun
from app.models.transaction import Transaction

import logging
from fastapi import Query

router = APIRouter(prefix="/reconciliations", tags=["Reconciliations"])

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

@router.post("/upload")
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename or Path(file.filename).suffix.lower() != ".csv":
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file."
        )

    try:
        content = await file.read(MAX_FILE_SIZE + 1)

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded CSV file is empty."
            )

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 5 MB limit."
            )
        decoded_content = content.decode("utf-8-sig")

        import csv
        from io import StringIO

        reader = csv.DictReader(StringIO(decoded_content))

        if reader.fieldnames is None:
            raise ValueError("CSV file is empty.")

        from app.services.csv_parser import validate_headers
        validate_headers(reader.fieldnames)

        raw_transactions = list(reader)

        processed_transactions = process_transactions(raw_transactions)

        from app.services.duplicate_detector import detect_duplicates
        processed_transactions = detect_duplicates(processed_transactions)

        report = calculate_reconciliation(processed_transactions)

        run = save_reconciliation(
            db=db,
            file_name=Path(file.filename).name,
            transactions=processed_transactions,
            report=report
        )

        return {
            "message": "CSV reconciled successfully.",
            "reconciliation_id": str(run.id),
            "total_transactions": run.total_transactions,
            "successful_transactions": run.successful_count,
            "gross_amount": run.gross_amount,
            "total_refunds": run.total_refunds,
            "total_fees": run.total_fees,
            "net_amount": run.net_amount
        }

    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="CSV file must use UTF-8 encoding."
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while processing the CSV."
        )




@router.get("/")
def get_reconciliations(
    db: Session = Depends(get_db)
):
    runs = (
        db.query(ReconciliationRun)
        .order_by(ReconciliationRun.created_at.desc())
        .all()
    )

    return runs


@router.get("/{run_id}")
def get_reconciliation(
    run_id: UUID,
    db: Session = Depends(get_db)
):
    run = db.query(ReconciliationRun).filter(
        ReconciliationRun.id == run_id
    ).first()

    if not run:
        raise HTTPException(
            status_code=404,
            detail="Reconciliation run not found."
        )

    return run



@router.get("/{run_id}/transactions")
def get_reconciliation_transactions(
    run_id: UUID,
    db: Session = Depends(get_db),
    limit: int = 100,
    offset: int = 0
):
    # Check whether reconciliation run exists
    run = db.query(ReconciliationRun).filter(
        ReconciliationRun.id == run_id
    ).first()

    if not run:
        raise HTTPException(
            status_code=404,
            detail="Reconciliation run not found."
        )

    # Retrieve transactions belonging to this run
    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.reconciliation_run_id == run_id
        )
        .order_by(Transaction.transaction_id)
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "reconciliation_id": str(run_id),
        "total_transactions": run.total_transactions,
        "returned_transactions": len(transactions),
        "transactions": [
            {
                "id": str(item.id),
                "transaction_id": item.transaction_id,
                "transaction_date": item.transaction_date,
                "amount": item.amount,
                "currency": item.currency,
                "status": item.status,
                "refund_amount": item.refund_amount,
                "fee": item.fee,
                "is_valid": item.is_valid,
                "is_duplicate": item.is_duplicate,
                "errors": item.errors
            }
            for item in transactions
        ]
    }
