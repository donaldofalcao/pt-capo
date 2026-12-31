import json
import sqlite3
import subprocess
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "db"
TEMP_DIR = BASE_DIR / "temp"

hunspell_path = "./hunspell/bin/analyze.exe"
aff_path = "./hunspell/dict/pt_PT/pt_PT.aff"
dic_path = "./hunspell/dict/pt_PT/pt_PT.dic"
words_to_check_path = "sample2.txt"

OUTPUT_DB = DB_DIR / "rhymer.db"
BATCH_SIZE = 10000
SAMPLE_SIZE = 50


def process_line(line: str):
    if " =  " in line:
        if "(" in line and ")" in line:
            form = line.split("(")[1].split(")")[0]
        else:
            form = line.split(" =  ")[0].strip()

        _, analysis_str = line.split(" =  ", 1)
        if " [" in analysis_str:
            lemma, analysis = analysis_str.split(" [", 1)
            analysis = analysis.replace("]", "")
        else:
            lemma, analysis = analysis_str, ""
        lemma = lemma.replace("st:", "").strip()
        lemma_analysis = analysis.split(",")
        lemma_analysis = [
            part.split("=")[1].strip()
            for part in lemma_analysis
            if part.strip().startswith("CAT=") or part.strip().startswith("PREAO=")
        ]
        lemma_analysis = ", ".join(lemma_analysis)
    else:
        form, lemma, lemma_analysis = None, None, None
    return form, lemma, lemma_analysis


def _validate_files():
    for rel_path in (hunspell_path, aff_path, dic_path, words_to_check_path):
        full_path = BASE_DIR / rel_path
        if not full_path.exists():
            raise FileNotFoundError(f"{full_path}")


def _init_db(db_path: Path) -> sqlite3.Connection:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA encoding = 'UTF-8';")
    cursor.execute("PRAGMA synchronous = OFF;")
    cursor.execute("PRAGMA journal_mode = MEMORY;")

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS db_table (
            form TEXT,
            cgram TEXT,
            reversed_form TEXT
        )
        """
    )
    return conn


def _export_samples(conn: sqlite3.Connection):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    cursor = conn.cursor()
    rows = cursor.execute(
        f"SELECT form, cgram, reversed_form FROM db_table LIMIT {SAMPLE_SIZE}"
    ).fetchall()

    base_name = f"sample_{OUTPUT_DB.stem}"
    txt_path = TEMP_DIR / f"{base_name}.txt"
    json_path = TEMP_DIR / f"{base_name}.json"

    with open(txt_path, "w", encoding="utf-8") as file:
        file.write('"FORM","CGRAM","REVERSED_FORM"\n')
        for form, cgram, reversed_form in rows:
            file.write(f'"{form}","{cgram}","{reversed_form}"\n')

    json_data = [{"FORM": r[0], "CGRAM": r[1], "REVERSED_FORM": r[2]} for r in rows]
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(json_data, file, ensure_ascii=False, indent=4)


def _show_summary(console: Console, conn: sqlite3.Connection, total: int):
    cursor = conn.cursor()
    encoding = cursor.execute("PRAGMA encoding;").fetchone()[0]
    sample = cursor.execute("SELECT * FROM db_table LIMIT 5").fetchall()

    table = Table(title=f"Summary: db/{OUTPUT_DB.name} ({total:,} records | {encoding})")
    table.add_column("Form", style="cyan")
    table.add_column("CGRAM", style="green")
    table.add_column("Reversed Form", style="yellow")

    for row in sample:
        table.add_row(*row)

    console.print(table)
    stem = OUTPUT_DB.stem
    console.print(
        f"[dim]Database: db/{stem}.db  |  Samples: temp/sample_{stem}.txt & temp/sample_{stem}.json[/dim]"
    )


def database(console: Console | None = None) -> Path:
    if console is None:
        console = Console()

    _validate_files()
    console.print(Panel.fit("[bold magenta]Module: Rhymer DB[/bold magenta]", border_style="magenta"))

    input_path = BASE_DIR / words_to_check_path
    with open(input_path, "rb") as f:
        total_lines = sum(1 for _ in f)

    conn = _init_db(OUTPUT_DB)
    cursor = conn.cursor()

    processed_entries = set()
    batch = []
    inserted_count = 0
    last_term_parsed = None

    command = [hunspell_path, aff_path, dic_path, words_to_check_path]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("[green]Indexing phonetic forms...", total=total_lines)

        p = None
        try:
            p = subprocess.Popen(
                command,
                cwd=BASE_DIR,
                stdout=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            assert p.stdout is not None
            for line in iter(p.stdout.readline, ""):
                if line.startswith("analyze("):
                    progress.advance(task, 1)

                if " =  " in line:
                    last_term_parsed = line
                    form, lemma, lemma_analysis = process_line(line)
                    if form is None or lemma is None or lemma_analysis is None:
                        continue
                    entry = (form, lemma_analysis)
                    if lemma_analysis and entry not in processed_entries:
                        processed_entries.add(entry)
                        batch.append((form, lemma_analysis, form[::-1]))

                        if len(batch) >= BATCH_SIZE:
                            cursor.executemany(
                                "INSERT INTO db_table VALUES (?, ?, ?)",
                                batch,
                            )
                            inserted_count += len(batch)
                            batch.clear()

            if batch:
                cursor.executemany(
                    "INSERT INTO db_table VALUES (?, ?, ?)",
                    batch,
                )
                inserted_count += len(batch)

        except Exception as e:
            conn.close()
            console.print(f"[bold red]Last term parsed before error:[/bold red] {last_term_parsed}")
            raise e
        finally:
            if p is not None:
                if p.stdout:
                    p.stdout.close()
                p.wait()

        try:
            progress.update(task, description="[yellow]Building rhyme indexes & samples...", completed=total_lines)
            cursor.execute("CREATE INDEX idx_reversed_form ON db_table(reversed_form);")
            cursor.execute("CREATE INDEX idx_cgram ON db_table(cgram);")
            conn.commit()
            _export_samples(conn)
            _show_summary(console, conn, inserted_count)
        finally:
            conn.close()

    return OUTPUT_DB


if __name__ == "__main__":
    print(
        "Error: This module cannot be executed directly. Please run 'python data_compiler.py' instead.",
        file=sys.stderr,
    )
    sys.exit(1)
