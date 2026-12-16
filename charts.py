import pandas as pd
import plotly.express as px
import streamlit as st


def show_all_charts(df):

    if df.empty:
        st.info("Abhi koi transaction available nahi.")
        return

    data = df.copy()
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce")
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data = data.dropna(subset=["amount", "date"])

    expenses = data[data["type"] == "Expense"].copy()
    income = data[data["type"] == "Income"].copy()

    st.subheader("Monthly Spending Trend")

    if not expenses.empty:
        expenses["Month"] = expenses["date"].dt.to_period("M").astype(str)
        monthly = expenses.groupby("Month", as_index=False)["amount"].sum()

        fig = px.bar(
            monthly,
            x="Month",
            y="amount",
            title="Monthly Expenses",
            color="amount",
            color_continuous_scale="Purples",
            template="plotly_white"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Category Comparison")

        category = expenses.groupby(
            "category", as_index=False
        )["amount"].sum()

        fig2 = px.bar(
            category,
            x="category",
            y="amount",
            color="category",
            title="Expenses by Category",
            template="plotly_white"
        )
        st.plotly_chart(fig2, use_container_width=True)

        st.subheader("Expense Distribution")

        fig3 = px.pie(
            category,
            names="category",
            values="amount",
            hole=0.5,
            title="Expense Breakdown",
            template="plotly_white"
        )
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("Abhi koi expense record nahi hai.")

    st.subheader("Income vs Expenses")

    totals = pd.DataFrame({
        "Type": ["Income", "Expense"],
        "Amount": [
            income["amount"].sum(),
            expenses["amount"].sum()
        ]
    })

    fig4 = px.bar(
        totals,
        x="Type",
        y="Amount",
        color="Type",
        title="Income and Expense Comparison",
        template="plotly_white"
    )

    st.plotly_chart(fig4, use_container_width=True)