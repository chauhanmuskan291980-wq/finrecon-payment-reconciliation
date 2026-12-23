
import streamlit as st
import plotly.express as px
import pandas as pd


def display_revenue_chart(data):
    trends = data["trends"]

    if not trends:
        st.info("No financial trend data available.")
        return

    df = pd.DataFrame(trends)

    df["gross_amount"] = df["gross_amount"] / 100
    df["net_amount"] = df["net_amount"] / 100

    chart = px.line(
        df,
        x="date",
        y=["gross_amount", "net_amount"],
        markers=True,
        title="Gross vs Net Revenue",
        labels={
            "value": "Amount (₹)",
            "date": "Date",
            "variable": "Metric"
        }
    )

    st.plotly_chart(chart, use_container_width=True)


def display_status_chart(data):
    distribution = data["distribution"]

    df = pd.DataFrame(distribution)

    chart = px.pie(
        df,
        names="status",
        values="count",
        hole=0.55,
        title="Transaction Status Distribution"
    )

    st.plotly_chart(chart, use_container_width=True)
