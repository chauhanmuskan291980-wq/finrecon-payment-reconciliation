
import streamlit as st


def display_metrics(data):
    financial = data["financial_summary"]

    st.subheader("Financial Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Transactions",
        data["total_transactions"]
    )

    col2.metric(
        "Successful",
        data["successful_transactions"]
    )

    col3.metric(
        "Gross Amount",
        f"₹{financial['gross_amount'] / 100:,.2f}"
    )

    col4.metric(
        "Net Amount",
        f"₹{financial['net_amount'] / 100:,.2f}"
    )
