
from fastapi import APIRouter, Depends
from sqlalchemy import func, case
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.transaction import Transaction

from datetime import date
from uuid import UUID
from fastapi import HTTPException
from app.models.reconciliation_run import ReconciliationRun

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


@router.get("/overview")
def get_analytics_overview(
    db: Session = Depends(get_db)
):
    successful_condition = (
        (Transaction.is_valid.is_(True))
        & (Transaction.status == "SUCCESS")
    )

    result = db.query(
        func.count(Transaction.id).label("total_transactions"),

        func.sum(
            case(
                (successful_condition, 1),
                else_=0
            )
        ).label("successful_transactions"),

        func.coalesce(
            func.sum(
                case(
                    (successful_condition, Transaction.amount),
                    else_=0
                )
            ), 0
        ).label("gross_amount"),

        func.coalesce(
            func.sum(
                case(
                    (successful_condition, Transaction.refund_amount),
                    else_=0
                )
            ), 0
        ).label("total_refunds"),

        func.coalesce(
            func.sum(
                case(
                    (successful_condition, Transaction.fee),
                    else_=0
                )
            ), 0
        ).label("total_fees"),

        func.sum(
            case(
                (Transaction.is_duplicate.is_(True), 1),
                else_=0
            )
        ).label("duplicate_transactions"),

        func.sum(
            case(
                (Transaction.is_valid.is_(False), 1),
                else_=0
            )
        ).label("invalid_transactions")

    ).one()

    gross_amount = int(result.gross_amount)
    total_refunds = int(result.total_refunds)
    total_fees = int(result.total_fees)

    net_amount = gross_amount - total_refunds - total_fees

    return {
        "total_transactions": result.total_transactions,
        "successful_transactions": int(result.successful_transactions or 0),
        "duplicate_transactions": int(result.duplicate_transactions or 0),
        "invalid_transactions": int(result.invalid_transactions or 0),
        "financial_summary": {
            "currency": "INR",
            "unit": "paise",
            "gross_amount": gross_amount,
            "total_refunds": total_refunds,
            "total_fees": total_fees,
            "net_amount": net_amount
        }
    }



@router.get("/status-distribution")
def get_status_distribution(
    db: Session = Depends(get_db)
):
    results = (
        db.query(
            Transaction.status,
            func.count(Transaction.id).label("count")
        )
        .filter(Transaction.is_valid.is_(True))
        .group_by(Transaction.status)
        .all()
    )

    status_counts = {
        "SUCCESS": 0,
        "FAILED": 0,
        "PENDING": 0
    }

    for status, count in results:
        if status in status_counts:
            status_counts[status] = count

    total = sum(status_counts.values())

    distribution = []

    for status, count in status_counts.items():
        percentage = (
            round((count / total) * 100, 2)
            if total > 0 else 0
        )

        distribution.append({
            "status": status,
            "count": count,
            "percentage": percentage
        })

    return {
        "total_valid_transactions": total,
        "distribution": distribution
    }



@router.get("/quality")
def get_data_quality(
    db: Session = Depends(get_db)
):
    result = db.query(
        func.count(Transaction.id).label("total"),

        func.sum(
            case(
                (Transaction.is_valid.is_(True), 1),
                else_=0
            )
        ).label("valid"),

        func.sum(
            case(
                (Transaction.is_valid.is_(False), 1),
                else_=0
            )
        ).label("invalid"),

        func.sum(
            case(
                (Transaction.is_duplicate.is_(True), 1),
                else_=0
            )
        ).label("duplicates")

    ).one()

    total = result.total or 0
    valid = result.valid or 0
    invalid = result.invalid or 0
    duplicates = result.duplicates or 0

    quality_percentage = (
        round((valid / total) * 100, 2)
        if total > 0 else 0
    )

    invalid_percentage = (
        round((invalid / total) * 100, 2)
        if total > 0 else 0
    )

    duplicate_percentage = (
        round((duplicates / total) * 100, 2)
        if total > 0 else 0
    )

    return {
        "total_transactions": total,
        "valid_transactions": valid,
        "invalid_transactions": invalid,
        "duplicate_transactions": duplicates,
        "quality_percentage": quality_percentage,
        "invalid_percentage": invalid_percentage,
        "duplicate_percentage": duplicate_percentage
    }



@router.get("/trends")
def get_financial_trends(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db)
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="start_date cannot be after end_date."
        )

    successful_condition = (
        (Transaction.is_valid.is_(True))
        & (Transaction.status == "SUCCESS")
    )

    query = db.query(
        Transaction.transaction_date.label("date"),

        func.count(Transaction.id).label("total_transactions"),

        func.sum(
            case(
                (successful_condition, 1),
                else_=0
            )
        ).label("successful_transactions"),

        func.coalesce(
            func.sum(
                case(
                    (successful_condition, Transaction.amount),
                    else_=0
                )
            ), 0
        ).label("gross_amount"),

        func.coalesce(
            func.sum(
                case(
                    (successful_condition, Transaction.refund_amount),
                    else_=0
                )
            ), 0
        ).label("total_refunds"),

        func.coalesce(
            func.sum(
                case(
                    (successful_condition, Transaction.fee),
                    else_=0
                )
            ), 0
        ).label("total_fees")

    ).filter(
        Transaction.transaction_date.isnot(None)
    )

    if start_date:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    results = (
        query
        .group_by(Transaction.transaction_date)
        .order_by(Transaction.transaction_date)
        .all()
    )

    trends = []

    for row in results:
        gross = int(row.gross_amount)
        refunds = int(row.total_refunds)
        fees = int(row.total_fees)

        trends.append({
            "date": row.date.isoformat(),
            "total_transactions": row.total_transactions,
            "successful_transactions": int(
                row.successful_transactions or 0
            ),
            "gross_amount": gross,
            "total_refunds": refunds,
            "total_fees": fees,
            "net_amount": gross - refunds - fees
        })

    return {
        "currency": "INR",
        "unit": "paise",
        "total_days": len(trends),
        "trends": trends
    }



@router.get("/reconciliation/{run_id}")
def get_reconciliation_analytics(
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

    total = run.total_transactions or 0
    successful = run.successful_count or 0

    transactions = db.query(
        func.count(Transaction.id).label("total"),

        func.sum(
            case(
                (Transaction.status == "SUCCESS", 1),
                else_=0
            )
        ).label("success_count"),

        func.sum(
            case(
                (Transaction.status == "FAILED", 1),
                else_=0
            )
        ).label("failed_count"),

        func.sum(
            case(
                (Transaction.status == "PENDING", 1),
                else_=0
            )
        ).label("pending_count"),

        func.sum(
            case(
                (Transaction.is_duplicate.is_(True), 1),
                else_=0
            )
        ).label("duplicates"),

        func.sum(
            case(
                (Transaction.is_valid.is_(False), 1),
                else_=0
            )
        ).label("invalid")
    ).filter(
        Transaction.reconciliation_run_id == run_id
    ).one()

    quality_percentage = (
        round(((total - (transactions.invalid or 0)) / total) * 100, 2)
        if total > 0 else 0
    )

    return {
        "reconciliation_id": str(run.id),
        "file_name": run.file_name,
        "created_at": run.created_at.isoformat(),
        "total_transactions": total,
        "transaction_status": {
            "successful": transactions.success_count or 0,
            "failed": transactions.failed_count or 0,
            "pending": transactions.pending_count or 0
        },
        "data_quality": {
            "valid_transactions": total - (transactions.invalid or 0),
            "invalid_transactions": transactions.invalid or 0,
            "duplicate_transactions": transactions.duplicates or 0,
            "quality_percentage": quality_percentage
        },
        "financial_summary": {
            "currency": "INR",
            "unit": "paise",
            "gross_amount": run.gross_amount,
            "total_refunds": run.total_refunds,
            "total_fees": run.total_fees,
            "net_amount": run.net_amount
        }
    }
