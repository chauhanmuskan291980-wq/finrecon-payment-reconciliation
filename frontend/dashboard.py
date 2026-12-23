
import streamlit as st
import pandas as pd

from services.api_client import (
    get_analytics_overview,
    get_status_distribution,
    get_data_quality,
    get_financial_trends,
    get_reconciliation_history,
    upload_csv
)

from components.metrics import display_metrics
from components.charts import (
    display_revenue_chart,
    display_status_chart
)


st.set_page_config(
    page_title="FinRecon Dashboard",
    page_icon="💳",
    layout="wide"
)


st.title("FinRecon")
st.caption("Payment Reconciliation & Financial Analytics")

st.divider()


# Sidebar
with st.sidebar:
    st.header("FinRecon")
    st.caption("Financial Operations Dashboard")

    if st.button("Refresh Dashboard", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.divider()

    st.subheader("Upload Payment CSV")

    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=["csv"]
    )

    if uploaded_file is not None:
        if st.button("Reconcile CSV", use_container_width=True):
            try:
                result = upload_csv(uploaded_file)
                st.success("CSV reconciled successfully!")
                st.json(result)
                st.cache_data.clear()
            except Exception as error:
                st.error(f"Upload failed: {error}")


# Load dashboard data
try:
    overview = get_analytics_overview()
    status_data = get_status_distribution()
    quality_data = get_data_quality()
    trends_data = get_financial_trends()
    history = get_reconciliation_history()

except Exception as error:
    st.error(f"Could not connect to the backend: {error}")
    st.info("Make sure FastAPI is running on http://localhost:8000")
    st.stop()


# Financial metrics
display_metrics(overview)

st.divider()


# Charts
left, right = st.columns(2)

with left:
    display_revenue_chart(trends_data)

with right:
    display_status_chart(status_data)


st.divider()


# Data quality
st.subheader("Data Quality")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Valid Transactions",
    quality_data["valid_transactions"]
)

col2.metric(
    "Invalid Transactions",
    quality_data["invalid_transactions"]
)

col3.metric(
    "Duplicate Transactions",
    quality_data["duplicate_transactions"]
)


st.divider()


# Reconciliation history
st.subheader("Recent Reconciliations")

if history:
    history_df = pd.DataFrame(history)
    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No reconciliation history available.")
