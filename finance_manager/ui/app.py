import streamlit as st
import pandas as pd
import sys
import os
from datetime import date

# Add project root to sys.path
# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from finance_manager.database.db_manager import DatabaseManager
from finance_manager.services.auth_service import AuthService
from finance_manager.services.transaction_service import TransactionService
from finance_manager.services.analytics_service import AnalyticsService

# Initialize Backend
@st.cache_resource
def get_services():
    db_manager = DatabaseManager()
    db_manager.initialize_database()
    return {
        'auth': AuthService(db_manager),
        'transaction': TransactionService(db_manager),
        'analytics': AnalyticsService(db_manager)
    }

services = get_services()

st.set_page_config(page_title="Personal Finance Manager", page_icon="💰", layout="wide")

def main():
    if 'user' not in st.session_state:
        st.session_state.user = None

    if not st.session_state.user:
        show_login_page()
    else:
        show_dashboard()

def show_login_page():
    st.title("💰 Smart Personal Finance Manager")
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")
            
            if submitted:
                user = services['auth'].login_user(username, password)
                if user:
                    st.session_state.user = user
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
    
    with tab2:
        with st.form("register_form"):
            new_user = st.text_input("Choose Username")
            new_pass = st.text_input("Choose Password", type="password")
            reg_submitted = st.form_submit_button("Register")
            
            if reg_submitted:
                try:
                    user = services['auth'].register_user(new_user, new_pass)
                    st.success(f"Registered {user.username}! You can now login.")
                except ValueError as e:
                    st.error(str(e))

def show_dashboard():
    user = st.session_state.user
    st.sidebar.title(f"User: {user.username}")
    
    menu = st.sidebar.radio("Navigation", ["Dashboard", "Add Transaction", "History"])
    
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()

    if menu == "Dashboard":
        render_dashboard(user.id)
    elif menu == "Add Transaction":
        render_add_transaction(user.id)
    elif menu == "History":
        render_history(user.id)

def render_dashboard(user_id):
    st.header("📊 Financial Overview")
    
    summary = services['analytics'].get_monthly_summary(user_id)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Income", f"₹{summary['income']:.2f}")
    col2.metric("Total Expenses", f"₹{summary['expense']:.2f}")
    col3.metric("Net Savings", f"₹{summary['savings']:.2f}", delta_color="normal")
    
    st.divider()
    
    col_chart, col_breakdown = st.columns([2, 1])
    
    with col_chart:
        st.subheader("Spending by Category")
        breakdown = services['analytics'].get_category_breakdown(user_id)
        if breakdown:
            data = pd.DataFrame(list(breakdown.items()), columns=['Category', 'Amount'])
            st.bar_chart(data.set_index('Category'))
        else:
            st.info("No expense data found.")

def render_add_transaction(user_id):
    st.header("➕ Add New Transaction")
    
    with st.form("transaction_form"):
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input("Amount", min_value=0.01, step=0.01)
            category = st.text_input("Category (e.g. Food, Salary)")
        
        with col2:
            type_ = st.selectbox("Type", ["expense", "income"])
            date_val = st.date_input("Date", date.today())
            
        desc = st.text_area("Description")
        receipt_file = st.file_uploader("Upload Receipt (Image/PDF)", type=['png', 'jpg', 'jpeg', 'pdf'])
        
        submitted = st.form_submit_button("Save Transaction")
        
        if submitted:
            receipt_path = None
            if receipt_file is not None:
                # Ensure directory
                upload_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'uploads')
                os.makedirs(upload_dir, exist_ok=True)
                
                # Simple file saving strategy. In prod, use UUIDs.
                file_ext = receipt_file.name.split('.')[-1]
                safe_name = f"{user_id}_{date.today().isoformat()}_{receipt_file.name}"
                save_path = os.path.join(upload_dir, safe_name)
                
                with open(save_path, "wb") as f:
                    f.write(receipt_file.getbuffer())
                
                # Store relative path or absolute? Absolute is easier for now, but relative is cleaner.
                receipt_path = save_path

            try:
                services['transaction'].add_transaction(
                    user_id, amount, category, type_, date_val.strftime("%Y-%m-%d"), desc, receipt_path
                )
                st.success("Transaction added successfully!")
            except ValueError as e:
                st.error(str(e))

def render_history(user_id):
    st.header("📜 Transaction History")
    
    transactions = services['transaction'].get_user_transactions(user_id)
    
    if not transactions:
        st.info("No transactions found.")
        return
        
    for t in transactions:
        with st.expander(f"{t.date} | {t.category} | ₹{t.amount:.2f} ({t.type})"):
            st.write(f"**Description:** {t.description}")
            if t.receipt_path and os.path.exists(t.receipt_path):
                st.image(t.receipt_path, caption="Receipt", use_column_width=True)
            elif t.receipt_path:
                st.warning(f"Receipt file missing at: {t.receipt_path}")
            else:
                st.info("No receipt attached.")
    
    # Original table view below if needed, or replace
    st.divider()
    st.caption("Tabular View")
    
    data = [
        {
            "Date": t.date,
            "Type": t.type,
            "Category": t.category,
            "Amount": t.amount,
            "Description": t.description,
            "Receipt": "✅" if t.receipt_path else "❌"
        }
        for t in transactions
    ]
    
    df = pd.DataFrame(data)
    
    def highlight_type(val):
        color = 'green' if val == 'income' else 'red'
        return f'color: {color}'
        
    st.dataframe(df.style.map(highlight_type, subset=['Type']), use_container_width=True)

if __name__ == "__main__":
    main()
