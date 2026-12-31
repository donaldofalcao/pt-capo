import argparse
import sys
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

import lemma_db
import rhymer_db

console = Console()


def parse_args():
    parser = argparse.ArgumentParser(
        description="CAP Data Compiler - SQLite Database Generator."
    )
    parser.add_argument(
        "--lemma",
        action="store_true",
        help="Build only the Lemma Finder database (db/lemma_finder.db).",
    )
    parser.add_argument(
        "--rhymer",
        action="store_true",
        help="Build only the Rhymer database (db/rhymer.db).",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Build both databases without opening the interactive menu.",
    )
    return parser.parse_args()


def print_banner():
    console.print(
        Panel.fit(
            "[bold white]CAP – Data Compiler[/bold white]\n[dim]Computational Analysis of Portuguese • Database Builder[/dim]",
            border_style="blue",
        )
    )


def run_build(lemma: bool, rhymer: bool):
    try:
        console.print()
        if lemma:
            lemma_db.database(console)
            console.print()

        if rhymer:
            rhymer_db.database(console)
            console.print()

        console.print("[bold green]✔ Compilation completed successfully![/bold green]")
        console.print("[dim]Databases saved in 'db/' and validation samples in 'temp/'.[/dim]\n")

    except FileNotFoundError as e:
        console.print(f"\n[bold red]✖ Missing required file:[/bold red] {e}\n")
    except Exception as e:
        console.print(f"\n[bold red]✖ Unexpected error during compilation:[/bold red] {e}\n")


def interactive_menu():
    while True:
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Option", style="bold cyan", justify="right")
        table.add_column("Description", style="white")
        table.add_column("Output", style="dim")

        table.add_row("[1]", "Build All Databases", "db/lemma_finder.db + db/rhymer.db")
        table.add_row("[2]", "Build Lemma Finder DB", "db/lemma_finder.db")
        table.add_row("[3]", "Build Rhymer DB", "db/rhymer.db")
        table.add_row("[0]", "Exit", "")

        console.print(Panel(table, title="[bold]Select Build Target[/bold]", border_style="cyan", expand=False))

        choice = Prompt.ask(
            "[bold yellow]Choose an option[/bold yellow]",
            choices=["1", "2", "3", "0"],
            default="1",
        )

        if choice == "1":
            run_build(lemma=True, rhymer=True)
        elif choice == "2":
            run_build(lemma=True, rhymer=False)
        elif choice == "3":
            run_build(lemma=False, rhymer=True)
        elif choice == "0":
            console.print("[dim]Exiting CAP Data Compiler. Goodbye![/dim]")
            break


def main():
    args = parse_args()
    print_banner()

    if args.all or args.lemma or args.rhymer:
        lemma = args.all or args.lemma
        rhymer = args.all or args.rhymer
        run_build(lemma=lemma, rhymer=rhymer)
    else:
        try:
            interactive_menu()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Operation cancelled by user.[/dim]")
            sys.exit(0)


if __name__ == "__main__":
    main()
