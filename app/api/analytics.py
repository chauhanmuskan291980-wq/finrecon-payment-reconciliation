
from fastapi import APIRouter, Depends
from sqlalchemy import func, case
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.transaction import Transaction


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
