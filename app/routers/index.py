
from fastapi import APIRouter, HTTPException
from typing import Optional
import sqlite3
from app.redis_client import redis_client
import pandas as pd
from datetime import datetime, timedelta

router = APIRouter()

DB_PATH = "/app/data/index.db"

def daterange(start_date, end_date):
    for n in range(int((end_date - start_date).days) + 1):
        yield start_date + timedelta(n)

@router.post("/build-index")
def build_index(start_date: str, end_date: Optional[str] = None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Parse dates
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d") if end_date else start_dt

    # For each day, select top 100 stocks by market cap
    for day in daterange(start_dt, end_dt):
        day_str = day.strftime("%Y-%m-%d")
        df = pd.read_sql_query(f"SELECT symbol, price, market_cap FROM daily_stock_data WHERE date = ? ORDER BY market_cap DESC LIMIT 100", conn, params=(day_str,))
        if df.empty:
            continue
        df["weight"] = 1.0 / len(df)
        # Save composition in DB and Redis
        for _, row in df.iterrows():
            cursor.execute("INSERT OR REPLACE INTO index_composition (date, symbol, weight) VALUES (?, ?, ?)", (day_str, row["symbol"], row["weight"]))
        redis_client.set(f"index:composition:{day_str}", df.to_json(orient="records"))
        # Calculate index return (equal-weighted)
        if day != start_dt:
            prev_day = (day - timedelta(days=1)).strftime("%Y-%m-%d")
            prev_df = pd.read_sql_query(f"SELECT symbol, price FROM daily_stock_data WHERE date = ? AND symbol IN (SELECT symbol FROM index_composition WHERE date = ?)", conn, params=(prev_day, day_str))
            if not prev_df.empty:
                merged = df.merge(prev_df, on="symbol", suffixes=("", "_prev"))
                merged["return"] = (merged["price"] - merged["price_prev"]) / merged["price_prev"]
                daily_return = merged["return"].mean()
                cursor.execute("SELECT cumulative_return FROM index_performance WHERE date = ?", (prev_day,))
                prev_cum = cursor.fetchone()
                cumulative_return = (prev_cum[0] if prev_cum else 0) + daily_return
                cursor.execute("INSERT OR REPLACE INTO index_performance (date, daily_return, cumulative_return) VALUES (?, ?, ?)", (day_str, daily_return, cumulative_return))
                redis_client.set(f"index:performance:{day_str}", pd.DataFrame({"date": [day_str], "daily_return": [daily_return], "cumulative_return": [cumulative_return]}).to_json(orient="records"))
        else:
            cursor.execute("INSERT OR REPLACE INTO index_performance (date, daily_return, cumulative_return) VALUES (?, ?, ?)", (day_str, 0, 0))
            redis_client.set(f"index:performance:{day_str}", pd.DataFrame({"date": [day_str], "daily_return": [0], "cumulative_return": [0]}).to_json(orient="records"))
    conn.commit()
    return {"message": f"Index built for {start_date} to {end_date or start_date}"}

@router.get("/index-performance")
def index_performance(start_date: str, end_date: str):
    # Try Redis cache first
    import json
    cached = []
    dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    while dt <= end_dt:
        key = f"index:performance:{dt.strftime('%Y-%m-%d')}"
        val = redis_client.get(key)
        if val:
            cached.extend(json.loads(val))
        dt += timedelta(days=1)
    if cached:
        return {"performance": cached}
    # Fallback to DB
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(
        "SELECT date, daily_return, cumulative_return FROM index_performance WHERE date BETWEEN ? AND ? ORDER BY date ASC",
        conn,
        params=(start_date, end_date)
    )
    return {"performance": df.to_dict(orient="records")}

@router.get("/index-composition")
def index_composition(date: str):
    import json
    key = f"index:composition:{date}"
    val = redis_client.get(key)
    if val:
        return {"composition": json.loads(val)}
    # Fallback to DB
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(
        "SELECT symbol, weight FROM index_composition WHERE date = ? ORDER BY symbol ASC",
        conn,
        params=(date,)
    )
    return {"composition": df.to_dict(orient="records")}

@router.get("/composition-changes")
def composition_changes(start_date: str, end_date: str):
    import json
    key = f"index:changes:{start_date}:{end_date}"
    val = redis_client.get(key)
    if val:
        return {"changes": json.loads(val)}
    # Fallback to DB
    conn = sqlite3.connect(DB_PATH)
    df_start = pd.read_sql_query(
        "SELECT symbol FROM index_composition WHERE date = ?",
        conn,
        params=(start_date,)
    )
    df_end = pd.read_sql_query(
        "SELECT symbol FROM index_composition WHERE date = ?",
        conn,
        params=(end_date,)
    )
    start_set = set(df_start["symbol"])
    end_set = set(df_end["symbol"])
    added = list(end_set - start_set)
    removed = list(start_set - end_set)
    redis_client.set(key, json.dumps({"added": added, "removed": removed}))
    return {"changes": {"added": added, "removed": removed}}
