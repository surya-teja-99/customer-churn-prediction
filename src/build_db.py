"""Load the cleaned churn data into a SQLite database (data/churn.db).

Run:  python src/build_db.py
Then:  sqlite3 data/churn.db < analysis.sql
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    df = pd.read_csv(ROOT / "data" / "cleaned.csv")
    db = ROOT / "data" / "churn.db"
    if db.exists():
        db.unlink()
    with sqlite3.connect(db) as conn:
        df.to_sql("customers", conn, index=False)
    print(f"Wrote {len(df):,} rows to {db} (table: customers)")


if __name__ == "__main__":
    main()
