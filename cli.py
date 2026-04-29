from rich.console import Console
from rich.panel import Panel
from rich.live import Live
from rich.table import Table
from rich import box
import time


class CLI:
    def __init__(self):
        self.console = Console()
        self.status = "Idle"
        self.conversation = []

    def show_welcome(self):
        welcome_text = """
[bold cyan]Voice AI Assistant[/bold cyan]
        """
        self.console.print(Panel(welcome_text, box=box.ROUNDED))

    def show_status(self, status):
        self.status = status
        self.console.print(f"[yellow]Status:[/yellow] {status}")

    def show_listening(self):
        self.console.print("[bold green]Listening...[/bold green] Press Ctrl+C to stop.")

    def show_processing(self):
        self.console.print("[bold blue]Processing with AI...[/bold blue]")

    def show_speaking(self):
        self.console.print("[bold magenta]Speaking response...[/bold magenta]")

    def show_conversation(self):
        table = Table(title="Conversation History", box=box.SIMPLE)
        table.add_column("Role", style="cyan")
        table.add_column("Message", style="white")

        for msg in self.conversation[-10:]:
            table.add_row(msg["role"], msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"])

        self.console.print(table)

    def add_message(self, role, content):
        self.conversation.append({"role": role, "content": content})

    def show_error(self, error):
        self.console.print(f"[bold red]Error:[/bold red] {error}")

    def show_help(self):
        help_text = """
[bold cyan]Commands:[/bold cyan]
- [green]voice[/green]: Start voice conversation
- [green]type[/green]: Type your message
- [green]history[/green]: Show conversation history
- [green]clear[/green]: Clear conversation history
- [green]exit[/green]: Exit the application
        """
        self.console.print(Panel(help_text, title="Help", box=box.ROUNDED))