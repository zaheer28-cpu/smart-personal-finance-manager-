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

def load_css():
    st.markdown("""
        <style>
        /* Import Google Font */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            color: #333;
        }
        
        /* Main Header Styling */
        .main-header {
            background: linear-gradient(90deg, #1E3A8A 0%, #3B82F6 100%);
            padding: 2rem;
            border-radius: 0 0 15px 15px;
            color: white;
            text-align: center;
            margin-bottom: 2rem;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }
        .main-header h1 {
            color: white !important;
            font-weight: 700;
            margin: 0;
            font-size: 2.5rem;
        }
        
        /* Card Styling for Metrics and Forms */
        .stMetric {
            background-color: #ffffff;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            border: 1px solid #e5e7eb;
        }
        
        /* Footer Styling */
        .footer {
            position: fixed;
            left: 0;
            bottom: 0;
            width: 100%;
            background-color: #1F2937;
            color: #9CA3AF;
            text-align: center;
            padding: 12px;
            font-size: 0.9rem;
            z-index: 100;
            border-top: 3px solid #3B82F6;
        }
        
        /* Button Styling */
        .stButton button {
            background-color: #1E3A8A;
            color: white;
            border-radius: 8px;
            padding: 0.5rem 1rem;
            border: none;
            transition: all 0.2s;
        }
        .stButton button:hover {
            background-color: #1d4ed8;
            transform: translateY(-1px);
        }
        </style>
    """, unsafe_allow_html=True)

def main():
    load_css()
    
    # Header with Custom Class
    st.markdown("""
        <div class="main-header">
            <h1>AM Infra and Electricals</h1>
        </div>
    """, unsafe_allow_html=True)
    
    if 'user' not in st.session_state:
        st.session_state.user = None

    if not st.session_state.user:
        show_login_page()
    else:
        show_dashboard()

    # Footer with Custom Class
    st.markdown(
        """
        <div class="footer">
            <p>License: <strong>AMINFRA2026</strong> | &copy; 2026 AM Infra and Electricals</p>
        </div>
        """,
        unsafe_allow_html=True
    )

def show_login_page():
    st.subheader("Login / Register")
    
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

    # Calculate Totals for the History View
    total_income = sum(t.amount for t in transactions if t.type == 'income')
    total_expense = sum(t.amount for t in transactions if t.type == 'expense')
    net_balance = total_income - total_expense

    st.subheader("Summary of History")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Income", f"₹{total_income:.2f}")
    c2.metric("Total Expenses", f"₹{total_expense:.2f}")
    c3.metric("Net Balance", f"₹{net_balance:.2f}")
    st.divider()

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
