"""SQLite answer persistence with additive migrations for Week 4."""
import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.getenv("CAPSTONE_DB_PATH", "data/capstone.sqlite3"))

def connect(path: str | Path | None = None) -> sqlite3.Connection:
    target = Path(path) if path is not None else DB_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(target)
    db.execute("CREATE TABLE IF NOT EXISTS answers (id INTEGER PRIMARY KEY, question TEXT NOT NULL, content TEXT NOT NULL)")
    cols = {row[1] for row in db.execute("PRAGMA table_info(answers)")}
    for name, definition in (("cost_usd", "REAL NOT NULL DEFAULT 0"), ("model", "TEXT NOT NULL DEFAULT 'unknown'"), ("schema_version", "TEXT NOT NULL DEFAULT 'v1'")):
        if name not in cols:
            db.execute(f"ALTER TABLE answers ADD COLUMN {name} {definition}")
    db.commit()
    return db

def save_answer(question: str, content: str, cost_usd: float, model: str, schema_version: str = "v1") -> None:
    with connect() as db:
        db.execute("INSERT INTO answers (question, content, cost_usd, model, schema_version) VALUES (?, ?, ?, ?, ?)", (question, content, cost_usd, model, schema_version))
