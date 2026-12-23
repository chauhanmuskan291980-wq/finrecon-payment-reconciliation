
import requests

API_BASE_URL = "http://localhost:8000"


def get_analytics_overview():
    response = requests.get(
        f"{API_BASE_URL}/analytics/overview",
        timeout=10
    )
    response.raise_for_status()
    return response.json()


def get_status_distribution():
    response = requests.get(
        f"{API_BASE_URL}/analytics/status-distribution",
        timeout=10
    )
    response.raise_for_status()
    return response.json()


def get_data_quality():
    response = requests.get(
        f"{API_BASE_URL}/analytics/quality",
        timeout=10
    )
    response.raise_for_status()
    return response.json()


def get_financial_trends():
    response = requests.get(
        f"{API_BASE_URL}/analytics/trends",
        timeout=10
    )
    response.raise_for_status()
    return response.json()


def get_reconciliation_history():
    response = requests.get(
        f"{API_BASE_URL}/reconciliations/",
        timeout=10
    )
    response.raise_for_status()
    return response.json()



def upload_csv(file):
    response = requests.post(
        f"{API_BASE_URL}/reconciliations/upload",
        files={
            "file": (
                file.name,
                file.getvalue(),
                "text/csv"
            )
        },
        timeout=60
    )
    response.raise_for_status()
    return response.json()


def get_reconciliation_history():
    response = requests.get(
        f"{API_BASE_URL}/reconciliations/",
        timeout=10
    )
    response.raise_for_status()
    return response.json()
