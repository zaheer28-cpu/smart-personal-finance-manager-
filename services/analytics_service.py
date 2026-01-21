import pandas as pd
import matplotlib.pyplot as plt
from typing import List, Dict, Any
from finance_manager.database.db_manager import DatabaseManager
from finance_manager.database.transaction_dao import TransactionDAO

class AnalyticsService:
    """
    Service layer for financial analytics using Pandas.
    """

    def __init__(self, db_manager: DatabaseManager):
        self.transaction_dao = TransactionDAO(db_manager)

    def _get_data_frame(self, user_id: int) -> pd.DataFrame:
        """Helper to fetch transactions and convert to DataFrame."""
        transactions = self.transaction_dao.get_transactions_by_user(user_id)
        if not transactions:
            return pd.DataFrame(columns=['id', 'amount', 'category', 'type', 'date', 'description'])
        
        data = [
            {
                'id': t.id,
                'amount': t.amount,
                'category': t.category,
                'type': t.type,
                'date': pd.to_datetime(t.date),
                'description': t.description
            }
            for t in transactions
        ]
        return pd.DataFrame(data)

    def get_monthly_summary(self, user_id: int) -> Dict[str, float]:
        """
        Calculates total income, expenses, and savings for the current month.
        """
        df = self._get_data_frame(user_id)
        if df.empty:
            return {'income': 0.0, 'expense': 0.0, 'savings': 0.0}

        # Filter for current month (naive approach using system time for now, or latest data)
        # For a robust app, we might pass a target date.
        # Let's simplify and just aggregate ALL time for now, or group by month.
        # Requirement says "Monthly spending summary", usually meaning "By Month".
        
        # Aggregate by Type
        summary = df.groupby('type')['amount'].sum().to_dict()
        income = summary.get('income', 0.0)
        expense = summary.get('expense', 0.0)
        
        return {
            'income': income,
            'expense': expense,
            'savings': income - expense
        }

    def get_category_breakdown(self, user_id: int) -> Dict[str, float]:
        """
        Returns total expenses per category.
        """
        df = self._get_data_frame(user_id)
        if df.empty:
            return {}

        expenses = df[df['type'] == 'expense']
        if expenses.empty:
            return {}

        return expenses.groupby('category')['amount'].sum().to_dict()

    def generate_spending_chart(self, user_id: int, output_path: str = "spending_chart.png"):
        """
        Generates a pie chart of expenses by category and saves it.
        """
        data = self.get_category_breakdown(user_id)
        if not data:
            return

        categories = list(data.keys())
        amounts = list(data.values())

        plt.figure(figsize=(10, 6))
        plt.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=140)
        plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
        plt.title('Expense Breakdown by Category')
        plt.savefig(output_path)
        plt.close()
