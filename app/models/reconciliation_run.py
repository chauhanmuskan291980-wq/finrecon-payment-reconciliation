
import uuid

from datetime import datetime, timezone

from sqlalchemy import String, Integer, BigInteger, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ReconciliationRun(Base):
    __tablename__ = "reconciliation_runs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    file_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="PENDING"
    )

    total_transactions: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    successful_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    gross_amount: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False
    )

    total_refunds: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False
    )

    total_fees: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False
    )

    net_amount: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
