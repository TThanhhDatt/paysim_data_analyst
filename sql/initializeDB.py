from pathlib import Path

import duckdb

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "paysim.csv"
DB_PATH = BASE_DIR / "data" / "paysim.duckdb"

conn = duckdb.connect(str(DB_PATH))

conn.execute("DROP TABLE IF EXISTS transactions")
conn.execute(f"""
    CREATE TABLE transactions AS
    SELECT * FROM read_csv_auto('{DATA_PATH.as_posix()}', header=True)
""")

n_rows = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
print(f"Database initialized with {n_rows} rows.")

conn.close()