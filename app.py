import streamlit as st
import pandas as pd

# Page Setup
st.set_page_config(page_title="Smart Expense Tracker", page_icon="💰", layout="wide")
st.title("💰 Personal Expense & Budget Tracker")
st.write("A Python web application to add, edit, delete, and visualize daily expenses.")

# 1. Store Expenses in Session Memory (List of Dictionaries)
if "expenses" not in st.session_state:
    st.session_state.expenses = [
        {"Item": "Groceries", "Category": "Food", "Amount": 1200.0},
        {"Item": "Metro Card Recharge", "Category": "Travel", "Amount": 500.0},
        {"Item": "Internet Bill", "Category": "Utilities", "Amount": 999.0},
    ]

# 2. Sidebar: Budget & Add Expense
st.sidebar.header("⚙️ Budget & Entry")
monthly_budget = st.sidebar.number_input("Set Monthly Budget (₹)", min_value=1000.0, value=10000.0, step=500.0)

st.sidebar.subheader("➕ Add New Expense")
item_name = st.sidebar.text_input("Expense Name (e.g., Lunch, Book)")
category = st.sidebar.selectbox("Category", ["Food", "Travel", "Utilities", "Shopping", "Entertainment", "Other"])
amount = st.sidebar.number_input("Amount (₹)", min_value=1.0, value=100.0, step=10.0)

if st.sidebar.button("Add Expense"):
    if not item_name.strip():
        st.sidebar.error("Please enter an expense name.")
    else:
        st.session_state.expenses.append({
            "Item": item_name.strip(),
            "Category": category,
            "Amount": float(amount)
        })
        st.sidebar.success(f"Added {item_name}!")
        st.rerun()

# 3. Sidebar: Edit or Delete Existing Expense
st.sidebar.divider()
st.sidebar.subheader("✏️ Edit / Delete Expense")

if st.session_state.expenses:
    expense_labels = [f"{i+1}. {e['Item']} (₹{e['Amount']})" for i, e in enumerate(st.session_state.expenses)]
    selected_label = st.sidebar.selectbox("Select Expense to Manage", expense_labels)
    selected_index = expense_labels.index(selected_label)
    selected_expense = st.session_state.expenses[selected_index]

    new_item = st.sidebar.text_input("Edit Name", value=selected_expense["Item"])
    categories = ["Food", "Travel", "Utilities", "Shopping", "Entertainment", "Other"]
    new_category = st.sidebar.selectbox("Edit Category", categories, index=categories.index(selected_expense["Category"]))
    new_amount = st.sidebar.number_input("Edit Amount (₹)", min_value=1.0, value=float(selected_expense["Amount"]), step=10.0)

    col_edit, col_del = st.sidebar.columns(2)
    with col_edit:
        if st.button("💾 Update"):
            if new_item.strip():
                st.session_state.expenses[selected_index] = {
                    "Item": new_item.strip(),
                    "Category": new_category,
                    "Amount": float(new_amount)
                }
                st.rerun()
    with col_del:
        if st.button("🗑️ Delete"):
            st.session_state.expenses.pop(selected_index)
            st.rerun()
else:
    st.sidebar.info("No expenses to edit or delete.")

# 4. Calculate Totals & Budget Status
df = pd.DataFrame(st.session_state.expenses)
total_spent = df["Amount"].sum() if not df.empty else 0.0
remaining_budget = monthly_budget - total_spent

col1, col2, col3 = st.columns(3)
col1.metric("Monthly Budget", f"₹{monthly_budget:,.2f}")
col2.metric("Total Spent", f"₹{total_spent:,.2f}")
col3.metric("Remaining Balance", f"₹{remaining_budget:,.2f}")

if remaining_budget < 0:
    st.error(f"⚠️ Budget Exceeded by ₹{abs(remaining_budget):,.2f}!")
elif remaining_budget < (monthly_budget * 0.2):
    st.warning("⚠️ Alert: Less than 20% of your monthly budget remains.")
else:
    st.success("✅ Your spending is within the healthy budget limit.")

st.divider()

# 5. Display Data Table & Category Chart
if not df.empty:
    left_col, right_col = st.columns(2)

    with left_col:
        st.subheader("📋 Expense History")
        st.dataframe(df, use_container_width=True, hide_index=True)

        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download Report (CSV)", data=csv_data, file_name="my_expenses.csv", mime="text/csv")

    with right_col:
        st.subheader("📊 Spending by Category")
        category_summary = df.groupby("Category")["Amount"].sum()
        st.bar_chart(category_summary)
else:
    st.info("No expenses recorded yet. Add one from the sidebar!")
