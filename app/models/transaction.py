
import uuid

from sqlalchemy import (
    String,
    BigInteger,
    Boolean,
    Date,
    ForeignKey,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    reconciliation_run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("reconciliation_runs.id"),
        nullable=False
    )

    transaction_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    transaction_date: Mapped[Date | None] = mapped_column(
        Date,
        nullable=True
    )

    amount: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True
    )

    currency: Mapped[str | None] = mapped_column(
        String(3),
        nullable=True
    )

    status: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    refund_amount: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True
    )

    fee: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True
    )

    is_duplicate: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    is_valid: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    errors: Mapped[list] = mapped_column(
        JSONB,
        default=list,
        nullable=False
    )

    raw_data: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False
    )
