
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database.session import SessionLocal
from app.models.reconciliation_run import ReconciliationRun
from app.models.transaction import Transaction


client = TestClient(app)


@pytest.fixture
def analytics_data():
    db = SessionLocal()

    run = ReconciliationRun(
        file_name="analytics_test.csv",
        status="COMPLETED",
        total_transactions=4,
        successful_count=1,
        gross_amount=10000,
        total_refunds=1000,
        total_fees=200,
        net_amount=8800
    )

    db.add(run)
    db.flush()

    test_date = date(2026, 12, 22)

    transactions = [
        Transaction(
            reconciliation_run_id=run.id,
            transaction_id="ANALYTICS001",
            transaction_date=test_date,
            amount=10000,
            currency="INR",
            status="SUCCESS",
            refund_amount=1000,
            fee=200,
            is_valid=True,
            is_duplicate=False,
            errors=[],
            raw_data={"transaction_id": "ANALYTICS001"}
        ),
        Transaction(
            reconciliation_run_id=run.id,
            transaction_id="ANALYTICS002",
            transaction_date=test_date,
            amount=5000,
            currency="INR",
            status="FAILED",
            refund_amount=0,
            fee=0,
            is_valid=True,
            is_duplicate=False,
            errors=[],
            raw_data={"transaction_id": "ANALYTICS002"}
        ),
        Transaction(
            reconciliation_run_id=run.id,
            transaction_id="ANALYTICS003",
            transaction_date=test_date,
            amount=7000,
            currency="INR",
            status="PENDING",
            refund_amount=0,
            fee=0,
            is_valid=True,
            is_duplicate=False,
            errors=[],
            raw_data={"transaction_id": "ANALYTICS003"}
        ),
        Transaction(
            reconciliation_run_id=run.id,
            transaction_id="ANALYTICS004",
            transaction_date=test_date,
            amount=30000,
            currency="INR",
            status="SUCCESS",
            refund_amount=0,
            fee=0,
            is_valid=False,
            is_duplicate=True,
            errors=["Duplicate transaction ID"],
            raw_data={"transaction_id": "ANALYTICS004"}
        )
    ]

    db.add_all(transactions)
    db.commit()

    run_id = run.id

    try:
        yield run_id
    finally:
        db.query(Transaction).filter(
            Transaction.reconciliation_run_id == run_id
        ).delete(synchronize_session=False)

        db.query(ReconciliationRun).filter(
            ReconciliationRun.id == run_id
        ).delete(synchronize_session=False)

        db.commit()
        db.close()


def test_analytics_overview(analytics_data):
    response = client.get("/analytics/overview")

    assert response.status_code == 200

    data = response.json()

    assert "financial_summary" in data
    assert data["total_transactions"] >= 4
    assert data["successful_transactions"] >= 1
    assert data["financial_summary"]["currency"] == "INR"


def test_status_distribution(analytics_data):
    response = client.get("/analytics/status-distribution")

    assert response.status_code == 200

    data = response.json()

    assert data["total_valid_transactions"] >= 3

    distribution = {
        item["status"]: item["count"]
        for item in data["distribution"]
    }

    assert distribution["SUCCESS"] >= 1
    assert distribution["FAILED"] >= 1
    assert distribution["PENDING"] >= 1


def test_data_quality(analytics_data):
    response = client.get("/analytics/quality")

    assert response.status_code == 200

    data = response.json()

    assert data["total_transactions"] >= 4
    assert data["valid_transactions"] >= 3
    assert data["invalid_transactions"] >= 1
    assert data["duplicate_transactions"] >= 1
    assert 0 <= data["quality_percentage"] <= 100


def test_financial_trends(analytics_data):
    response = client.get(
        "/analytics/trends",
        params={
            "start_date": "2026-12-22",
            "end_date": "2026-12-22"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_days"] >= 1

    trend = next(
        item for item in data["trends"]
        if item["date"] == "2026-12-22"
    )

    assert trend["total_transactions"] >= 4
    assert trend["successful_transactions"] >= 1
    assert trend["gross_amount"] >= 10000


def test_reconciliation_analytics(analytics_data):
    response = client.get(
        f"/analytics/reconciliation/{analytics_data}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_transactions"] == 4
    assert data["transaction_status"]["successful"] == 2
    assert data["transaction_status"]["failed"] == 1
    assert data["transaction_status"]["pending"] == 1

    assert data["data_quality"]["valid_transactions"] == 3
    assert data["data_quality"]["invalid_transactions"] == 1
    assert data["data_quality"]["duplicate_transactions"] == 1

    financial = data["financial_summary"]

    assert financial["gross_amount"] == 10000
    assert financial["total_refunds"] == 1000
    assert financial["total_fees"] == 200
    assert financial["net_amount"] == 8800
