
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services.csv_parser import process_transactions
from app.services.reconciliation import calculate_reconciliation
from app.services.persistence import save_reconciliation


router = APIRouter(prefix="/reconciliations", tags=["Reconciliations"])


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
        content = await file.read()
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
