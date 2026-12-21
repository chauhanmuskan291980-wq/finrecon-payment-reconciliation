
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200


def test_upload_csv():
    with open("sample_data/payments.csv", "rb") as file:
        response = client.post(
            "/reconciliations/upload",
            files={
                "file": (
                    "payments.csv",
                    file,
                    "text/csv"
                )
            }
        )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "CSV reconciled successfully."
    assert data["total_transactions"] > 0
    assert "reconciliation_id" in data


def test_get_reconciliations():
    response = client.get("/reconciliations/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_invalid_reconciliation_id():
    response = client.get(
        "/reconciliations/00000000-0000-0000-0000-000000000000"
    )

    assert response.status_code == 404
