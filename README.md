# Smart Personal Finance Manager

A comprehensive, production-grade CLI application for managing personal finances. This project demonstrates clean architecture, object-oriented design, and robust data handling using Python.

## 🚀 Features

*   **Secure Authentication**: User registration and login with safe password hashing.
*   **Expense & Income Tracking**: efficient CRUD operations for your financial transactions.
*   **Budgeting**: Set and monitor monthly budgets per category.
*   **Data Persistence**: Reliable SQLite storage.
*   **Analytics Dashboard**: Visual insights using Pandas and Matplotlib.
*   **Interactive CLI**: Professional command-line interface with rich text support.

## 🛠️ Technology Stack

*   **Language**: Python 3.10+
*   **Database**: SQLite3
*   **Analysis**: Pandas
*   **Visualization**: Matplotlib
*   **Testing**: Pytest
*   **UI**: Rich (for TUI elements)

## 📁 Project Structure

```
finance_manager/
├── database/       # Database connection and schema management
├── models/         # Data transfer objects and domain models
├── services/       # Business logic layer (Auth, Finance, Analytics)
├── ui/             # Command-line interface and menu handlers
├── utils/          # Helper functions (hashing, validators)
├── tests/          # Unit and integration tests
├── main.py         # Application entry point
└── requirements.txt
```

## 🔧 Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/finance_manager.git
    cd finance_manager
    ```

2.  **Create a virtual environment** (recommended):
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r finance_manager/requirements.txt
    ```

## 🏃 Usage

Run the application from the root directory:

```bash
python3 -m finance_manager.main
```

Follow the on-screen menu to register an account and start tracking your finances!

## 🧪 Testing

Run the test suite using pytest:

```bash
pytest finance_manager/tests
```

## 📝 License

MIT License
****
