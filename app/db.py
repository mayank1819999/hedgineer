import sqlite3
from pathlib import Path

DB_PATH = Path("/app/data/index.db")

# Ensure DB directory exists
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Table creation
cursor.execute('''CREATE TABLE IF NOT EXISTS stock_metadata (
    symbol TEXT PRIMARY KEY,
    name TEXT,
    sector TEXT
)''')
cursor.execute('''CREATE TABLE IF NOT EXISTS daily_stock_data (
    symbol TEXT,
    date TEXT,
    price REAL,
    market_cap REAL,
    PRIMARY KEY (symbol, date)
)''')
cursor.execute('''CREATE TABLE IF NOT EXISTS index_composition (
    date TEXT,
    symbol TEXT,
    weight REAL,
    PRIMARY KEY (date, symbol)
)''')
cursor.execute('''CREATE TABLE IF NOT EXISTS index_performance (
    date TEXT PRIMARY KEY,
    daily_return REAL,
    cumulative_return REAL
)''')
conn.commit()
