"""Ensure the public railway evaluation dataset is complete."""
import csv
from pathlib import Path

def test_railway_questions():
    with Path("data/questions.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 10
    assert sum(row["difficulty"] == "hard" for row in rows) >= 2
    assert len({row["question"] for row in rows}) == 10
    assert all(row["source_url"].startswith("https://") for row in rows)
