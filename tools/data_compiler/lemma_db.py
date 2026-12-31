import json
import sqlite3
import subprocess
import sys
import tempfile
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
words_to_check_path = "sample1.txt"

OUTPUT_DB = DB_DIR / "lemma_finder.db"
BATCH_SIZE = 10000
SAMPLE_SIZE = 50


def parse_hunspell_lemma(line: str) -> tuple[str, str] | None:
    """Extracts (form, lemma) from a Hunspell analyze output line."""
    if " =  " not in line:
        return None

    if "(" in line and ")" in line:
        form = line.split("(")[1].split(")")[0].strip()
    else:
        form = line.split(" =  ")[0].strip()

    _, analysis_str = line.split(" =  ", 1)
    if " [" in analysis_str:
        lemma_part, _ = analysis_str.split(" [", 1)
    else:
        lemma_part = analysis_str

    lemma = lemma_part.replace("st:", "").strip()
    return (form, lemma) if form and lemma else None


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
            lemma TEXT,
            cgram TEXT
        )
        """
    )
    return conn


def _export_samples(conn: sqlite3.Connection):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    cursor = conn.cursor()
    rows = cursor.execute(
        f"SELECT form, lemma, cgram FROM db_table LIMIT {SAMPLE_SIZE}"
    ).fetchall()

    base_name = f"sample_{OUTPUT_DB.stem}"
    txt_path = TEMP_DIR / f"{base_name}.txt"
    json_path = TEMP_DIR / f"{base_name}.json"

    with open(txt_path, "w", encoding="utf-8") as file:
        file.write('"FORM","LEMMA","CGRAM"\n')
        for form, lemma, cgram in rows:
            file.write(f'"{form}","{lemma}","{cgram}"\n')

    json_data = [{"FORM": r[0], "LEMMA": r[1], "CGRAM": r[2]} for r in rows]
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(json_data, file, ensure_ascii=False, indent=4)


def _show_summary(console: Console, conn: sqlite3.Connection, total: int):
    cursor = conn.cursor()
    encoding = cursor.execute("PRAGMA encoding;").fetchone()[0]
    sample = cursor.execute("SELECT * FROM db_table LIMIT 5").fetchall()

    table = Table(title=f"Summary: db/{OUTPUT_DB.name} ({total:,} records | {encoding})")
    table.add_column("Form", style="cyan")
    table.add_column("Lemma", style="magenta")
    table.add_column("CGRAM", style="green")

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
    console.print(Panel.fit("[bold cyan]Module: Lemma Finder DB[/bold cyan]", border_style="cyan"))

    input_path = BASE_DIR / words_to_check_path
    with open(input_path, "rb") as f:
        total_lines = sum(1 for _ in f)

    conn = _init_db(OUTPUT_DB)
    cursor = conn.cursor()

    unique_forms: set[str] = set()
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", delete=False, suffix=".txt") as tmp_words:
        tmp_words_path = Path(tmp_words.name)
        with open(input_path, "r", encoding="utf-8", errors="replace") as f_in:
            for raw_line in f_in:
                line = raw_line.strip()
                if not line:
                    continue
                form = line.split("\t", 1)[0].strip()
                if form and form not in unique_forms:
                    unique_forms.add(form)
                    tmp_words.write(f"{form}\n")

    lemma_map: dict[str, str] = {}
    inserted_count = 0

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task_hunspell = progress.add_task("[green]Resolving lemmas via Hunspell...", total=len(unique_forms))
            command = [hunspell_path, aff_path, dic_path, str(tmp_words_path)]

            p = subprocess.Popen(
                command,
                cwd=BASE_DIR,
                stdout=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            try:
                assert p.stdout is not None
                for line in iter(p.stdout.readline, ""):
                    if line.startswith("analyze("):
                        progress.advance(task_hunspell, 1)

                    if " =  " in line:
                        parsed = parse_hunspell_lemma(line)
                        if parsed:
                            form, lemma = parsed
                            if form not in lemma_map:
                                lemma_map[form] = lemma
            finally:
                if p.stdout:
                    p.stdout.close()
                p.wait()
            progress.update(task_hunspell, completed=len(unique_forms))

            task_db = progress.add_task("[cyan]Inserting into SQLite...", total=total_lines)
            processed_entries: set[tuple[str, str, str]] = set()
            batch: list[tuple[str, str, str]] = []

            with open(input_path, "r", encoding="utf-8", errors="replace") as f_in:
                for raw_line in f_in:
                    progress.advance(task_db, 1)
                    line = raw_line.strip()
                    if not line or "\t" not in line:
                        continue

                    form, cgram = line.split("\t", 1)
                    form = form.strip()
                    cgram = cgram.strip()
                    if not form or not cgram:
                        continue

                    lemma = lemma_map.get(form, form)
                    entry = (form, lemma, cgram)

                    if entry not in processed_entries:
                        processed_entries.add(entry)
                        batch.append(entry)

                        if len(batch) >= BATCH_SIZE:
                            cursor.executemany(
                                "INSERT INTO db_table (form, lemma, cgram) VALUES (?, ?, ?)",
                                batch,
                            )
                            inserted_count += len(batch)
                            batch.clear()

            if batch:
                cursor.executemany(
                    "INSERT INTO db_table (form, lemma, cgram) VALUES (?, ?, ?)",
                    batch,
                )
                inserted_count += len(batch)

            progress.update(task_db, description="[yellow]Building search indexes & samples...", completed=total_lines)
            cursor.execute("CREATE INDEX idx_form ON db_table(form);")
            conn.commit()
            _export_samples(conn)

    except Exception:
        conn.close()
        raise
    finally:
        if tmp_words_path.exists():
            tmp_words_path.unlink()

    _show_summary(console, conn, inserted_count)
    conn.close()
    return OUTPUT_DB


if __name__ == "__main__":
    print(
        "Error: This module cannot be executed directly. Please run 'python data_compiler.py' instead.",
        file=sys.stderr,
    )
    sys.exit(1)
