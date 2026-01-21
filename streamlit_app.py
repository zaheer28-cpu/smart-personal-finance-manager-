import streamlit as st
import pandas as pd
import sys
import os
from datetime import date, datetime, timedelta

# Import visualization libraries with error handling
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    st.error("Plotly is required for charts. Please install it: pip install plotly")

try:
    from streamlit_extras.colored_header import colored_header
    from streamlit_extras.metric_cards import style_metric_cards
    STREAMLIT_EXTRAS_AVAILABLE = True
except ImportError:
    STREAMLIT_EXTRAS_AVAILABLE = False
    # Define fallback functions
    def colored_header(label, description, color_name):
        st.header(label)
        st.write(description)
    
    def style_metric_cards(**kwargs):
        pass

# Import from finance_manager package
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

st.set_page_config(
    page_title="Personal Finance Manager", 
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_css(theme="light"):
    """Load CSS based on selected theme (light or dark)"""
    
    if theme == "dark":
        # Dark Theme CSS - Enhanced Visibility
        st.markdown("""
            <style>
            @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&family=Inter:wght@400;600;700&display=swap');
            
            /* Dark Theme Global */
            html, body, [class*="css"] {
                font-family: 'Poppins', 'Inter', sans-serif;
                background-color: #1a1a2e !important;
                color: #eaeaea !important;
            }
            
            [data-testid="stAppViewContainer"] {
                background-color: #1a1a2e !important;
            }
            
            /* All text elements */
            p, span, div, label, h1, h2, h3, h4, h5, h6 {
                color: #eaeaea !important;
            }
            
            /* Streamlit markdown text */
            [data-testid="stMarkdown"] {
                color: #eaeaea !important;
            }
            
            /* Form labels */
            label {
                color: #eaeaea !important;
            }
            
            /* Radio button text */
            [data-testid="stRadio"] label {
                color: #eaeaea !important;
            }
            
            /* Tab text */
            .stTabs [data-baseweb="tab-list"] button {
                color: #cbd5e0 !important;
            }
            
            .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
                color: white !important;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            }
            
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            
            .main-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 2.5rem 2rem;
                border-radius: 0 0 30px 30px;
                color: white;
                text-align: center;
                margin-bottom: 2.5rem;
                box-shadow: 0 10px 40px rgba(102, 126, 234, 0.5);
                animation: slideDown 0.6s ease-out;
            }
            
            @keyframes slideDown {
                from { transform: translateY(-100px); opacity: 0; }
                to { transform: translateY(0); opacity: 1; }
            }
            
            .main-header h1 {
                color: white !important;
                font-weight: 700;
                margin: 0;
                font-size: 3rem;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.4);
                letter-spacing: 1px;
            }
            
            .main-header p {
                margin-top: 0.5rem;
                font-size: 1.1rem;
                opacity: 0.9;
                color: white !important;
            }
            
            [data-testid="stSidebar"] {
                background: linear-gradient(180deg, #16213e 0%, #0f3460 100%) !important;
            }
            
            [data-testid="stSidebar"] * {
                color: #eaeaea !important;
            }
            
            div[data-testid="stMetric"] {
                background: linear-gradient(135deg, #25324d 0%, #1f2937 100%);
                padding: 1.5rem;
                border-radius: 15px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.5);
                border: 1px solid #3d4f6b;
                transition: all 0.3s ease;
            }
            
            div[data-testid="stMetric"] label {
                color: #cbd5e0 !important;
            }
            
            div[data-testid="stMetric"] [data-testid="stMetricValue"] {
                color: #ffffff !important;
            }
            
            div[data-testid="stMetric"]:hover {
                transform: translateY(-5px);
                box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
            }
            
            /* ALL BUTTONS - Force Visibility */
            .stButton button,
            .stButton > button,
            button[kind="primary"],
            button[kind="primaryFormSubmit"],
            button[kind="secondary"],
            button[type="submit"],
            .stFormSubmitButton button,
            .stFormSubmitButton > button,
            [data-testid="stFormSubmitButton"] button,
            div[data-testid="stFormSubmitButton"] button {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
                color: #ffffff !important;
                border-radius: 12px !important;
                padding: 0.75rem 2rem !important;
                border: 2px solid #667eea !important;
                font-weight: 600 !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 15px rgba(102, 126, 234, 0.6) !important;
                opacity: 1 !important;
                visibility: visible !important;
            }
            
            .stButton button:hover,
            .stButton > button:hover,
            button[kind="primary"]:hover,
            button[kind="primaryFormSubmit"]:hover,
            button[type="submit"]:hover,
            .stFormSubmitButton button:hover,
            [data-testid="stFormSubmitButton"] button:hover {
                transform: translateY(-2px) !important;
                box-shadow: 0 6px 20px rgba(102, 126, 234, 0.8) !important;
                background: linear-gradient(135deg, #764ba2 0%, #667eea 100%) !important;
                color: #ffffff !important;
            }
            
            /* Ensure all button text is white and visible */
            .stButton button p,
            .stButton button span,
            .stButton button div,
            button[type="submit"] p,
            button[type="submit"] span,
            button[type="submit"] div,
            .stFormSubmitButton button p,
            .stFormSubmitButton button span,
            .stFormSubmitButton button div,
            [data-testid="stFormSubmitButton"] button p,
            [data-testid="stFormSubmitButton"] button span,
            [data-testid="stFormSubmitButton"] button div {
                color: #ffffff !important;
                opacity: 1 !important;
                visibility: visible !important;
            }
            
            /* Input fields with better visibility */
            .stTextInput input, .stNumberInput input, .stSelectbox select, .stTextArea textarea {
                background-color: #25324d !important;
                color: #ffffff !important;
                border-radius: 10px;
                border: 2px solid #3d4f6b;
                padding: 0.75rem;
                transition: all 0.3s ease;
            }
            
            .stTextInput input::placeholder, .stTextArea textarea::placeholder {
                color: #9ca3af !important;
            }
            
            .stTextInput input:focus, .stNumberInput input:focus, .stSelectbox select:focus, .stTextArea textarea:focus {
                border-color: #667eea;
                box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.3);
                background-color: #2d3a52 !important;
            }
            
            /* Select dropdown */
            .stSelectbox [data-baseweb="select"] {
                background-color: #25324d !important;
            }
            
            /* Dropdown menu options */
            [data-baseweb="popover"] {
                background-color: #25324d !important;
            }
            
            [role="listbox"] {
                background-color: #25324d !important;
            }
            
            [role="option"] {
                background-color: #25324d !important;
                color: #ffffff !important;
            }
            
            [role="option"]:hover {
                background-color: #667eea !important;
                color: white !important;
            }
            
            /* Select dropdown arrow and text */
            .stSelectbox select {
                background-color: #25324d !important;
                color: #ffffff !important;
            }
            
            .stSelectbox div[data-baseweb="select"] > div {
                background-color: #25324d !important;
                color: #ffffff !important;
            }
            
            /* Date input */
            .stDateInput input {
                background-color: #25324d !important;
                color: #ffffff !important;
                border: 2px solid #3d4f6b;
            }
            
            /* File uploader */
            [data-testid="stFileUploader"] {
                background-color: #25324d;
                border: 2px dashed #3d4f6b;
                border-radius: 10px;
                padding: 1rem;
            }
            
            [data-testid="stFileUploader"] label {
                color: #cbd5e0 !important;
            }
            
            [data-testid="stFileUploader"] section {
                background-color: #25324d !important;
                border-color: #3d4f6b !important;
            }
            
            /* Browse files button */
            [data-testid="stFileUploader"] button {
                background-color: #ffffff !important;
                color: #1a202c !important;
                border: 2px solid #667eea !important;
                border-radius: 8px;
                padding: 0.5rem 1.5rem;
                font-weight: 600;
                transition: all 0.3s ease;
            }
            
            [data-testid="stFileUploader"] button:hover {
                background-color: #667eea !important;
                color: white !important;
                transform: translateY(-2px);
            }
            
            [data-testid="stFileUploader"] small {
                color: #9ca3af !important;
            }
            
            /* Expander */
            .streamlit-expanderHeader {
                background: linear-gradient(135deg, #25324d 0%, #1f2937 100%);
                border-radius: 10px;
                font-weight: 600;
                border: 1px solid #3d4f6b;
                color: #eaeaea !important;
            }
            
            [data-testid="stExpander"] {
                background-color: #1f2937;
                border: 1px solid #3d4f6b;
            }
            
            /* Dataframe */
            [data-testid="stDataFrame"] {
                background-color: #25324d;
            }
            
            /* Info/Success/Error boxes */
            .stAlert {
                background-color: #25324d !important;
                color: #eaeaea !important;
                border-radius: 10px;
            }
            
            .footer {
                position: fixed;
                left: 0;
                bottom: 0;
                width: 100%;
                background: linear-gradient(90deg, #0f3460 0%, #16213e 100%);
                color: #cbd5e0;
                text-align: center;
                padding: 1rem;
                font-size: 0.9rem;
                z-index: 100;
                border-top: 3px solid #667eea;
                box-shadow: 0 -5px 20px rgba(0,0,0,0.3);
            }
            </style>
        """, unsafe_allow_html=True)
    else:
        # Light Theme CSS
        st.markdown("""
            <style>
            @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&family=Inter:wght@400;600;700&display=swap');
            
            html, body, [class*="css"] {
                font-family: 'Poppins', 'Inter', sans-serif;
                color: #1a202c;
            }
            
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            
            .main-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 2.5rem 2rem;
                border-radius: 0 0 30px 30px;
                color: white;
                text-align: center;
                margin-bottom: 2.5rem;
                box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
                animation: slideDown 0.6s ease-out;
            }
            
            @keyframes slideDown {
                from { transform: translateY(-100px); opacity: 0; }
                to { transform: translateY(0); opacity: 1; }
            }
            
            .main-header h1 {
                color: white !important;
                font-weight: 700;
                margin: 0;
                font-size: 3rem;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
                letter-spacing: 1px;
            }
            
            .main-header p {
                margin-top: 0.5rem;
                font-size: 1.1rem;
                opacity: 0.9;
            }
            
            [data-testid="stSidebar"] {
                background: linear-gradient(180deg, #f7fafc 0%, #edf2f7 100%);
            }
            
            div[data-testid="stMetric"] {
                background: linear-gradient(135deg, #ffffff 0%, #f7fafc 100%);
                padding: 1.5rem;
                border-radius: 15px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.08);
                border: 1px solid #e2e8f0;
                transition: all 0.3s ease;
            }
            
            div[data-testid="stMetric"]:hover {
                transform: translateY(-5px);
                box-shadow: 0 8px 25px rgba(0,0,0,0.12);
            }
            
            .stButton button {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border-radius: 12px;
                padding: 0.75rem 2rem;
                border: none;
                font-weight: 600;
                transition: all 0.3s ease;
                box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
            }
            
            .stButton button:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
                background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
            }
            
            .stTextInput input, .stNumberInput input, .stSelectbox select, .stTextArea textarea {
                border-radius: 10px;
                border: 2px solid #e2e8f0;
                padding: 0.75rem;
                transition: all 0.3s ease;
            }
            
            .stTextInput input:focus, .stNumberInput input:focus, .stSelectbox select:focus, .stTextArea textarea:focus {
                border-color: #667eea;
                box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
            }
            
            .streamlit-expanderHeader {
                background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
                border-radius: 10px;
                font-weight: 600;
                border: 1px solid #e2e8f0;
            }
            
            .footer {
                position: fixed;
                left: 0;
                bottom: 0;
                width: 100%;
                background: linear-gradient(90deg, #1a202c 0%, #2d3748 100%);
                color: #cbd5e0;
                text-align: center;
                padding: 1rem;
                font-size: 0.9rem;
                z-index: 100;
                border-top: 3px solid #667eea;
                box-shadow: 0 -5px 20px rgba(0,0,0,0.1);
            }
            </style>
        """, unsafe_allow_html=True)

def main():
    # Initialize theme in session state
    if 'theme' not in st.session_state:
        st.session_state.theme = 'light'
    
    load_css(st.session_state.theme)
    
    # Animated Header
    st.markdown("""
        <div class="main-header">
            <h1>AM Infra and Electricals</h1>
            <p>Smart Personal Finance Management System</p>
        </div>
    """, unsafe_allow_html=True)
    
    if 'user' not in st.session_state:
        st.session_state.user = None

    if not st.session_state.user:
        show_login_page()
    else:
        show_dashboard()

    # Enhanced Footer
    st.markdown(
        """
        <div class="footer">
            <p>© 2026 AM Infra and Electricals</p>
        </div>
        """,
        unsafe_allow_html=True
    )

def show_login_page():
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 🔐 Welcome Back")
        st.markdown("---")
        
        tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])
        
        with tab1:
            with st.form("login_form", clear_on_submit=False):
                st.markdown("#### Enter your credentials")
                username = st.text_input("👤 Username", placeholder="Enter your username")
                password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
                
                col_a, col_b, col_c = st.columns([1, 2, 1])
                with col_b:
                    submitted = st.form_submit_button("🚀 Login", use_container_width=True)
                
                if submitted:
                    if not username or not password:
                        st.error("⚠️ Please fill in all fields")
                    else:
                        with st.spinner("🔄 Authenticating..."):
                            user = services['auth'].login_user(username, password)
                            if user:
                                st.session_state.user = user
                                st.success("✅ Login successful!")
                                st.balloons()
                                st.rerun()
                            else:
                                st.error("❌ Invalid username or password")
        
        with tab2:
            with st.form("register_form", clear_on_submit=True):
                st.markdown("#### Create your account")
                new_user = st.text_input("👤 Choose Username", placeholder="Pick a unique username")
                new_pass = st.text_input("🔒 Choose Password", type="password", placeholder="Create a strong password")
                confirm_pass = st.text_input("🔒 Confirm Password", type="password", placeholder="Re-enter your password")
                
                col_a, col_b, col_c = st.columns([1, 2, 1])
                with col_b:
                    reg_submitted = st.form_submit_button("✨ Create Account", use_container_width=True)
                
                if reg_submitted:
                    if not new_user or not new_pass or not confirm_pass:
                        st.error("⚠️ Please fill in all fields")
                    elif new_pass != confirm_pass:
                        st.error("❌ Passwords do not match")
                    elif len(new_pass) < 6:
                        st.warning("⚠️ Password should be at least 6 characters long")
                    else:
                        try:
                            user = services['auth'].register_user(new_user, new_pass)
                            st.success(f"🎉 Account created for {user.username}! Please login.")
                            st.balloons()
                        except ValueError as e:
                            st.error(f"❌ {str(e)}")

def show_dashboard():
    user = st.session_state.user
    
    # Get current page from URL query params
    query_params = st.query_params
    current_page = query_params.get("page", "dashboard")
    
    # Sidebar with Theme Toggle
    with st.sidebar:
        st.markdown(f"### 👤 {user.username}")
        st.markdown("---")
        
        # Theme Toggle
        theme_icon = "🌙" if st.session_state.theme == "light" else "☀️"
        theme_text = "Dark Mode" if st.session_state.theme == "light" else "Light Mode"
        
        if st.button(f"{theme_icon} {theme_text}", use_container_width=True):
            st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"
            st.rerun()
        
        st.markdown("---")
        
        # Navigation with URL updates
        if st.button("🏠 Dashboard", use_container_width=True, type="secondary" if current_page != "dashboard" else "primary"):
            st.query_params["page"] = "dashboard"
            st.rerun()
            
        if st.button("➕ Add Transaction", use_container_width=True, type="secondary" if current_page != "add-transaction" else "primary"):
            st.query_params["page"] = "add-transaction"
            st.rerun()
            
        if st.button("📄 Upload Challan", use_container_width=True, type="secondary" if current_page != "challan" else "primary"):
            st.query_params["page"] = "challan"
            st.rerun()
            
        if st.button("📜 History", use_container_width=True, type="secondary" if current_page != "history" else "primary"):
            st.query_params["page"] = "history"
            st.rerun()
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user = None
            st.query_params.clear()
            st.rerun()

    # Render the appropriate page based on URL
    if current_page == "add-transaction":
        render_add_transaction(user.id)
    elif current_page == "challan":
        render_challan(user.id)
    elif current_page == "history":
        render_history(user.id)
    else:  # default to dashboard
        render_dashboard(user.id)

def render_dashboard(user_id):
    colored_header(
        label="📊 Financial Dashboard",
        description="Overview of your financial health",
        color_name="violet-70"
    )
    
    summary = services['analytics'].get_monthly_summary(user_id)
    
    # Metrics Row
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Total Income",
            value=f"₹{summary['income']:,.2f}",
            delta="Income"
        )
    
    with col2:
        st.metric(
            label="Total Expenses",
            value=f"₹{summary['expense']:,.2f}",
            delta="Expenses",
            delta_color="inverse"
        )
    
    with col3:
        delta_value = summary['savings']
        st.metric(
            label="Net Savings",
            value=f"₹{summary['savings']:,.2f}",
            delta=f"{'Profit' if delta_value > 0 else 'Loss'}",
            delta_color="normal" if delta_value > 0 else "inverse"
        )
    
    style_metric_cards(
        background_color="#FFFFFF",
        border_left_color="#667eea",
        border_color="#e2e8f0",
        box_shadow=True
    )
    
    st.markdown("---")
    
    # Charts Row
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        st.markdown("### 📈 Spending Breakdown")
        breakdown = services['analytics'].get_category_breakdown(user_id)
        
        if breakdown:
            df = pd.DataFrame(list(breakdown.items()), columns=['Category', 'Amount'])
            
            if PLOTLY_AVAILABLE:
                # Interactive Plotly Bar Chart
                fig = px.bar(
                    df,
                    x='Category',
                    y='Amount',
                    color='Amount',
                    color_continuous_scale='Viridis',
                    title='Expenses by Category',
                    labels={'Amount': 'Amount (₹)'},
                    height=400
                )
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family="Poppins, sans-serif"),
                    showlegend=False
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                # Fallback to Streamlit's built-in bar chart
                st.bar_chart(df.set_index('Category'))
        else:
            st.info("📊 No expense data available yet")
    
    with col_right:
        st.markdown("### 🥧 Category Distribution")
        
        if breakdown:
            if PLOTLY_AVAILABLE:
                # Interactive Pie Chart
                fig = px.pie(
                    df,
                    values='Amount',
                    names='Category',
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(
                    height=400,
                    showlegend=False,
                    font=dict(family="Poppins, sans-serif")
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                # Fallback to simple table display
                st.dataframe(df, use_container_width=True)
        else:
            st.info("🥧 Add expenses to see distribution")

def render_add_transaction(user_id):
    colored_header(
        label="➕ Add New Transaction",
        description="Record your income or expenses",
        color_name="green-70"
    )
    
    with st.form("transaction_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            amount = st.number_input("💵 Amount (₹)", min_value=0.01, step=0.01, help="Enter the transaction amount")
            category = st.text_input("🏷️ Category", placeholder="e.g., Food, Salary, Rent", help="Categorize your transaction")
        
        with col2:
            type_ = st.selectbox("📊 Type", ["expense", "income"], help="Select transaction type")
            date_val = st.date_input("📅 Date", date.today(), help="Transaction date")
        
        desc = st.text_area("📝 Description", placeholder="Add notes about this transaction (optional)")
        receipt_file = st.file_uploader("📎 Upload Receipt (Optional)", type=['png', 'jpg', 'jpeg', 'pdf'], help="Attach a receipt or invoice")
        
        col_a, col_b, col_c = st.columns([1, 1, 1])
        with col_b:
            submitted = st.form_submit_button("💾 Save Transaction", use_container_width=True)
        
        if submitted:
            if not category:
                st.error("⚠️ Please enter a category")
            else:
                receipt_path = None
                if receipt_file is not None:
                    upload_dir = os.path.join('uploads')
                    os.makedirs(upload_dir, exist_ok=True)
                    
                    safe_name = f"{user_id}_{date.today().isoformat()}_{receipt_file.name}"
                    save_path = os.path.join(upload_dir, safe_name)
                    
                    with open(save_path, "wb") as f:
                        f.write(receipt_file.getbuffer())
                    
                    receipt_path = save_path

                try:
                    with st.spinner("💫 Saving transaction..."):
                        services['transaction'].add_transaction(
                            user_id, amount, category, type_, date_val.strftime("%Y-%m-%d"), desc, receipt_path
                        )
                    st.success("✅ Transaction added successfully!")
                    st.balloons()
                except ValueError as e:
                    st.error(f"❌ {str(e)}")

def render_challan(user_id):
    colored_header(
        label="📄 Upload Challan",
        description="Upload payment challans and receipts",
        color_name="orange-70"
    )
    
    with st.form("challan_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            challan_number = st.text_input("Challan Number", placeholder="e.g., CH-2026-001", help="Enter unique challan number")
            amount = st.number_input("Amount (₹)", min_value=0.01, step=0.01, help="Enter challan amount")
            challan_date = st.date_input("Challan Date", date.today(), help="Date of challan")
        
        with col2:
            payment_type = st.selectbox("Payment Type", ["Tax Payment", "Utility Bill", "Government Fee", "License Fee", "Other"], help="Type of payment")
            category = st.text_input("Category", placeholder="e.g., GST, Electricity", help="Categorize the payment")
        
        description = st.text_area("Description", placeholder="Add any additional notes (optional)")
        
        challan_file = st.file_uploader(
            "Upload Challan Document", 
            type=['png', 'jpg', 'jpeg', 'pdf'], 
            help="Upload challan copy in PDF or image format"
        )
        
        col_a, col_b, col_c = st.columns([1, 1, 1])
        with col_b:
            submitted = st.form_submit_button("📤 Upload Challan", use_container_width=True)
        
        if submitted:
            if not challan_number:
                st.error("⚠️ Please enter challan number")
            elif not challan_file:
                st.error("⚠️ Please upload challan document")
            else:
                # Save challan file
                upload_dir = os.path.join('uploads', 'challans')
                os.makedirs(upload_dir, exist_ok=True)
                
                file_ext = challan_file.name.split('.')[-1]
                safe_name = f"{user_id}_{challan_number.replace(' ', '_')}_{date.today().isoformat()}.{file_ext}"
                save_path = os.path.join(upload_dir, safe_name)
                
                with open(save_path, "wb") as f:
                    f.write(challan_file.getbuffer())
                
                # Store challan as a specialized transaction
                try:
                    with st.spinner("💫 Uploading challan..."):
                        services['transaction'].add_transaction(
                            user_id, 
                            amount, 
                            f"CHALLAN - {category}" if category else f"CHALLAN - {payment_type}",
                            "expense",  # Challans are typically expenses
                            challan_date.strftime("%Y-%m-%d"), 
                            f"Challan #{challan_number} | {payment_type} | {description}",
                            save_path
                        )
                    st.success(f"✅ Challan #{challan_number} uploaded successfully!")
                    st.balloons()
                except ValueError as e:
                    st.error(f"❌ {str(e)}")
    
    # Show recent challans
    st.markdown("---")
    
    all_transactions = services['transaction'].get_user_transactions(user_id)
    challan_transactions = [t for t in all_transactions if t.category and 'CHALLAN' in t.category.upper()]
    
    col_header, col_download = st.columns([3, 1])
    with col_header:
        st.markdown("### 📋 Recent Challans")
    with col_download:
        if challan_transactions:
            # Prepare Excel download for challans
            from io import BytesIO
            
            excel_data = []
            for t in challan_transactions:
                excel_data.append({
                    "Date": str(t.date),
                    "Category": t.category,
                    "Amount": t.amount,
                    "Description": t.description or "N/A",
                    "Has Document": "Yes" if t.receipt_path else "No"
                })
            
            excel_df = pd.DataFrame(excel_data)
            
            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                excel_df.to_excel(writer, index=False, sheet_name='Challans')
            
            buffer.seek(0)
            
            st.download_button(
                label="📥 Download Excel",
                data=buffer,
                file_name=f"challans_{date.today().isoformat()}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    
    if challan_transactions:
        for t in challan_transactions[:5]:  # Show last 5 challans
            with st.expander(f"📄 {t.date} | {t.category} | ₹{t.amount:,.2f}", expanded=False):
                col_a, col_b = st.columns([2, 1])
                
                with col_a:
                    st.markdown(f"**Amount:** ₹{t.amount:,.2f}")
                    st.markdown(f"**Description:** {t.description or 'No description'}")
                    st.markdown(f"**Date:** {t.date}")
                
                with col_b:
                    if t.receipt_path and os.path.exists(t.receipt_path):
                        if t.receipt_path.lower().endswith('.pdf'):
                            st.markdown(f"📄 [View PDF]({t.receipt_path})")
                        else:
                            st.image(t.receipt_path, caption="Challan Document", use_container_width=True)
                    elif t.receipt_path:
                        st.warning("⚠️ Document missing")
                    else:
                        st.info("📎 No document")
    else:
        st.info("📭 No challans uploaded yet. Upload your first challan above!")


def render_history(user_id):
    colored_header(
        label="📜 Transaction History",
        description="View and manage your transactions",
        color_name="blue-70"
    )
    
    transactions = services['transaction'].get_user_transactions(user_id)
    
    if not transactions:
        st.info("📭 No transactions found. Start by adding your first transaction!")
        return

    # Summary Cards
    total_income = sum(t.amount for t in transactions if t.type == 'income')
    total_expense = sum(t.amount for t in transactions if t.type == 'expense')
    net_balance = total_income - total_expense

    st.markdown("### Summary")
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.metric("Total Income", f"₹{total_income:,.2f}")
    with c2:
        st.metric("Total Expenses", f"₹{total_expense:,.2f}")
    with c3:
        st.metric("Net Balance", f"₹{net_balance:,.2f}")
    
    style_metric_cards(
        background_color="#FFFFFF",
        border_left_color="#48bb78" if net_balance > 0 else "#f56565",
        border_color="#e2e8f0",
        box_shadow=True
    )
    
    st.markdown("---")
    
    # Transaction Timeline
    st.markdown("### 📅 Transaction Timeline")
    
    for t in transactions:
        icon = "📥" if t.type == 'income' else "📤"
        color = "green" if t.type == 'income' else "red"
        
        with st.expander(f"{icon} {t.date} | **{t.category}** | ₹{t.amount:,.2f}", expanded=False):
            col_a, col_b = st.columns([2, 1])
            
            with col_a:
                st.markdown(f"**Type:** :{color}[{t.type.upper()}]")
                st.markdown(f"**Description:** {t.description or 'No description'}")
                st.markdown(f"**Date:** {t.date}")
            
            with col_b:
                if t.receipt_path and os.path.exists(t.receipt_path):
                    st.image(t.receipt_path, caption="Receipt", use_container_width=True)
                elif t.receipt_path:
                    st.warning("⚠️ Receipt missing")
                else:
                    st.info("📎 No receipt")
    
    # Data Table
    st.markdown("---")
    
    col_header, col_download = st.columns([3, 1])
    with col_header:
        st.markdown("### Data Table")
    with col_download:
        # Prepare Excel download
        from io import BytesIO
        
        # Create DataFrame for Excel export
        excel_data = []
        for t in transactions:
            excel_data.append({
                "Date": str(t.date),
                "Type": t.type.upper(),
                "Category": t.category,
                "Amount": t.amount,
                "Description": t.description or "N/A",
                "Has Receipt": "Yes" if t.receipt_path else "No"
            })
        
        excel_df = pd.DataFrame(excel_data)
        
        # Create Excel file in memory
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            excel_df.to_excel(writer, index=False, sheet_name='Transactions')
        
        buffer.seek(0)
        
        st.download_button(
            label="📥 Download Excel",
            data=buffer,
            file_name=f"transactions_{date.today().isoformat()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    
    df_data = []
    for t in transactions:
        df_data.append({
            "Date": t.date,
            "Type": t.type.upper(),
            "Category": t.category,
            "Amount (₹)": f"₹{t.amount:,.2f}",
            "Receipt": "✅" if t.receipt_path else "❌"
        })
    
    df = pd.DataFrame(df_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

if __name__ == "__main__":
    main()
