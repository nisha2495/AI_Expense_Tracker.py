import streamlit as st
import sqlite3
import pandas as pd
from datetime import date
from charts import show_all_charts

st.set_page_config(
    page_title="AI Expense Tracker Pro",
    page_icon="💰",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #f5f6fa;
}
[data-testid="stSidebar"] {
    background-color: #172554;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
h1, h2, h3 {
    color: #172554;
}
.stButton button {
    background-color: #6d28d9;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

conn = sqlite3.connect("ai_expenses.db", check_same_thread=False)

conn.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    type TEXT,
    category TEXT,
    amount REAL,
    note TEXT
)
""")
conn.commit()


def load_data():
    return pd.read_sql_query(
        "SELECT * FROM transactions ORDER BY date DESC",
        conn
    )


st.sidebar.title("💰 Expense Tracker")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add Transaction", "Analytics", "All Transactions", "AI Assistant"]
)

st.title("💰 AI Expense Tracker Pro")
st.caption("Manage your income and expenses easily.")

df = load_data()

if page == "Dashboard":

    st.subheader("Financial Dashboard")

    income = df[df["type"] == "Income"]["amount"].sum()
    expense = df[df["type"] == "Expense"]["amount"].sum()
    balance = income - expense

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Income", f"Rs. {income:,.2f}")
    c2.metric("Total Expenses", f"Rs. {expense:,.2f}")
    c3.metric("Balance", f"Rs. {balance:,.2f}")

    st.subheader("Recent Transactions")
    st.dataframe(df.head(10), use_container_width=True)

elif page == "Add Transaction":

    st.subheader("Add New Transaction")

    with st.form("transaction_form"):

        transaction_date = st.date_input("Date", date.today())

        transaction_type = st.selectbox(
            "Transaction Type",
            ["Income", "Expense"]
        )

        category = st.selectbox(
            "Category",
            [
                "Food",
                "Shopping",
                "Transport",
                "Bills",
                "Education",
                "Health",
                "Salary",
                "Business",
                "Other"
            ]
        )

        amount = st.number_input(
            "Amount (Rs.)",
            min_value=0.0,
            step=100.0
        )

        note = st.text_input("Description")

        submit = st.form_submit_button("Save Transaction")

        if submit:
            if amount <= 0:
                st.error("Amount zero se zyada hona chahiye.")
            else:
                conn.execute(
                    """
                    INSERT INTO transactions
                    (date, type, category, amount, note)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        str(transaction_date),
                        transaction_type,
                        category,
                        amount,
                        note
                    )
                )
                conn.commit()
                st.success("Transaction saved successfully!")
                st.rerun()

elif page == "Analytics":

    st.subheader("📊 Financial Analytics")

    show_all_charts(df)

elif page == "All Transactions":

    st.subheader("All Transactions")

    if not df.empty:
        st.dataframe(df, use_container_width=True)

        transaction_id = st.number_input(
            "Transaction ID to delete",
            min_value=0,
            step=1
        )

        if st.button("Delete Transaction"):
            if transaction_id in df["id"].values:
                conn.execute(
                    "DELETE FROM transactions WHERE id = ?",
                    (transaction_id,)
                )
                conn.commit()
                st.success("Transaction deleted!")
                st.rerun()
            else:
                st.error("Invalid transaction ID.")
    else:
        st.info("No transactions found.")
elif page == "AI Assistant":

    st.subheader("🤖 AI Expense Assistant")

    st.write("Ask questions about your expenses.")

    question = st.text_input(
        "Ask your question"
    )

    if st.button("Get Answer"):

        if question:

            income = df[df["type"] == "Income"]["amount"].sum()
            expense = df[df["type"] == "Expense"]["amount"].sum()
            balance = income - expense

            q = question.lower()

            if "income" in q:
                st.success(f"Your total income is Rs. {income:,.2f}")

            elif "expense" in q:
                st.success(f"Your total expenses are Rs. {expense:,.2f}")

            elif "balance" in q:
                st.success(f"Your remaining balance is Rs. {balance:,.2f}")

            else:
                st.info(
                    f"Your income is Rs. {income:,.2f}, "
                    f"expenses are Rs. {expense:,.2f}, "
                    f"and balance is Rs. {balance:,.2f}."
                )

        else:
            st.warning("Please enter a question.")