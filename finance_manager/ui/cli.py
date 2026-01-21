from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, FloatPrompt, IntPrompt
from datetime import date
from typing import Optional

from finance_manager.services.auth_service import AuthService
from finance_manager.services.transaction_service import TransactionService
from finance_manager.services.analytics_service import AnalyticsService
from finance_manager.models.user import User

console = Console()

class CliApp:
    def __init__(self, auth_service: AuthService, transaction_service: TransactionService, analytics_service: AnalyticsService):
        self.auth_service = auth_service
        self.transaction_service = transaction_service
        self.analytics_service = analytics_service
        self.current_user: Optional[User] = None

    def start(self):
        console.print(Panel.fit("[bold green]Smart Personal Finance Manager[/bold green]", subtitle="Welcome"))
        while True:
            if not self.current_user:
                self.show_auth_menu()
            else:
                self.show_main_dashboard()

    def show_auth_menu(self):
        console.print("\n[bold blue]--- Authentication ---[/bold blue]")
        console.print("1. [green]Login[/green]")
        console.print("2. [yellow]Register[/yellow]")
        console.print("3. [red]Exit[/red]")
        
        choice = Prompt.ask("Select option", choices=["1", "2", "3"])
        
        if choice == "1":
            self.login()
        elif choice == "2":
            self.register()
        elif choice == "3":
            console.print("Goodbye!")
            exit(0)

    def login(self):
        username = Prompt.ask("Username")
        password = Prompt.ask("Password", password=True)
        user = self.auth_service.login_user(username, password)
        if user:
            self.current_user = user
            console.print(f"[bold green]Login successful! Welcome, {user.username}.[/bold green]")
        else:
            console.print("[bold red]Invalid credentials.[/bold red]")

    def register(self):
        username = Prompt.ask("New Username")
        password = Prompt.ask("New Password", password=True)
        try:
            user = self.auth_service.register_user(username, password)
            console.print(f"[bold green]Registration successful! You can now login as {user.username}.[/bold green]")
        except ValueError as e:
            console.print(f"[bold red]Error: {e}[/bold red]")

    def show_main_dashboard(self):
        console.print(f"\n[bold cyan]--- Dashboard ({self.current_user.username}) ---[/bold cyan]")
        console.print("1. [green]Add Transaction[/green]")
        console.print("2. [blue]View Transactions[/blue]")
        console.print("3. [magenta]Analytics Summary[/magenta]")
        console.print("4. [yellow]Generate Chart[/yellow]")
        console.print("5. [red]Logout[/red]")
        
        choice = Prompt.ask("Select option", choices=["1", "2", "3", "4", "5"])
        
        if choice == "1":
            self.add_transaction()
        elif choice == "2":
            self.view_transactions()
        elif choice == "3":
            self.show_analytics()
        elif choice == "4":
            self.generate_chart()
        elif choice == "5":
            self.current_user = None
            console.print("[yellow]Logged out.[/yellow]")

    def add_transaction(self):
        console.print("\n[bold]Add New Transaction[/bold]")
        amount = FloatPrompt.ask("Amount")
        category = Prompt.ask("Category (e.g., Food, Salary)")
        type_ = Prompt.ask("Type", choices=["income", "expense"])
        date_str = Prompt.ask("Date (YYYY-MM-DD)", default=date.today().isoformat())
        description = Prompt.ask("Description", default="")

        try:
            t = self.transaction_service.add_transaction(
                self.current_user.id, amount, category, type_, date_str, description
            )
            console.print(f"[bold green]Transaction added! ID: {t.id}[/bold green]")
        except ValueError as e:
            console.print(f"[bold red]Error: {e}[/bold red]")

    def view_transactions(self):
        transactions = self.transaction_service.get_user_transactions(self.current_user.id)
        if not transactions:
            console.print("[italic]No transactions found.[/italic]")
            return

        table = Table(title="Transaction History")
        table.add_column("ID", justify="right", style="cyan", no_wrap=True)
        table.add_column("Date", style="magenta")
        table.add_column("Type", style="green")
        table.add_column("Category", style="yellow")
        table.add_column("Amount", justify="right", style="green")
        table.add_column("Description")

        for t in transactions:
            color = "green" if t.type == "income" else "red"
            table.add_row(
                str(t.id), 
                str(t.date), 
                t.type, 
                t.category, 
                f"[{color}]{t.amount:.2f}[/{color}]", 
                t.description or ""
            )

        console.print(table)

    def show_analytics(self):
        summary = self.analytics_service.get_monthly_summary(self.current_user.id)
        breakdown = self.analytics_service.get_category_breakdown(self.current_user.id)
        
        console.print(Panel(
            f"Total Income: [green]{summary['income']:.2f}[/green]\n"
            f"Total Expense: [red]{summary['expense']:.2f}[/red]\n"
            f"Net Savings: [blue]{summary['savings']:.2f}[/blue]", 
            title="Monthly Summary"
        ))

        if breakdown:
            table = Table(title="Expense Breakdown")
            table.add_column("Category", style="yellow")
            table.add_column("Amount", justify="right", style="red")
            
            for cat, amt in breakdown.items():
                table.add_row(cat, f"{amt:.2f}")
            console.print(table)

    def generate_chart(self):
        filename = Prompt.ask("Enter filename for chart", default="spending_chart.png")
        self.analytics_service.generate_spending_chart(self.current_user.id, filename)
        console.print(f"[bold green]Chart saved to {filename}[/bold green]")
