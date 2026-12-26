"""One SQLite file with ad spend, leads and budgets."""

import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
TABLES = ("ads_daily", "leads", "budgets")


def connect(path: str = ":memory:") -> sqlite3.Connection:
    """Open the database, and create the tables the first time."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    if not db.execute("SELECT 1 FROM sqlite_master WHERE name = 'leads'").fetchone():
        db.executescript((HERE / "schema.sql").read_text(encoding="utf-8"))
    return db


def load(db: sqlite3.Connection, folder: Path) -> None:
    """Read one CSV file per table. The names in the first line are the columns."""
    for table in TABLES:
        with open(folder / f"{table}.csv", encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        insert(db, table, rows)
    db.commit()


def insert(db: sqlite3.Connection, table: str, rows: list[dict]) -> None:
    columns = [c["name"] for c in db.execute(f"PRAGMA table_info({table})")]
    names = [c for c in columns if c in rows[0]]
    marks = ", ".join(f":{n}" for n in names)
    # The table and column names come from schema.sql, never from a file or a visitor.
    db.executemany(f"INSERT INTO {table} ({', '.join(names)}) VALUES ({marks})", rows)  # noqa: S608


def query(db: sqlite3.Connection, name: str, **values) -> list[dict]:
    """Run one file from the sql folder."""
    text = (HERE / "sql" / f"{name}.sql").read_text(encoding="utf-8")
    return [dict(row) for row in db.execute(text, values)]
