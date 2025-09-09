import logging
import sys
"""
Background job to fetch daily market cap and price data for top US stocks.
Evaluates Yahoo Finance and Alpha Vantage, stores at least 30 trading days in SQLite.
"""
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)
import sqlite3
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import sys
import logging
logger = logging.getLogger(__name__)
DB_PATH = "/app/data/index.db"


# Alpha Vantage API (requires free API key)

# Expanded list of 200 major US stock symbols (S&P 500 subset, tech, finance, healthcare, etc.)
TOP_STOCKS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "BRK-B", "JPM", "V",
    "UNH", "HD", "MA", "PG", "LLY", "AVGO", "XOM", "MRK", "COST", "ABBV",
    "WMT", "CVX", "MCD", "ADBE", "PEP", "KO", "BAC", "CRM", "TMO", "ACN",
    "AMD", "DHR", "LIN", "TXN", "NEE", "PM", "AMGN", "HON", "UNP", "ORCL",
    "LOW", "MS", "INTC", "SBUX", "AMAT", "CAT", "DE", "MDT", "ISRG", "BKNG",
    "SPGI", "BLK", "SYK", "GS", "LRCX", "NOW", "ELV", "C", "TGT", "VRTX",
    "CI", "GE", "CB", "SCHW", "PLD", "ADI", "ZTS", "GILD", "MO", "CSCO",
    "REGN", "BSX", "MMC", "ADP", "FISV", "EW", "PGR", "MU", "FDX", "APD",
    "HUM", "CL", "ITW", "EOG", "PXD", "AON", "CME", "ROP", "MNST", "MCK",
    "KDP", "AIG", "TRV", "NOC", "DOW", "ETN", "TFC", "AFL", "EXC", "PSA",
    "OXY", "ALL", "DLR", "VLO", "PCAR", "FIS", "PRU", "WELL", "STZ", "HCA",
    "VICI", "WMB", "MTD", "SRE", "ECL", "TDG", "AEE", "AEP", "ED", "PEG",
    "CMS", "DTE", "NI", "FE", "AES", "NRG", "CNP", "LNT", "PNW", "PPL",
    "AWK", "ATO", "XEL", "EVRG", "UGI", "SWX", "SR", "ES", "NEE", "D",
    "SO", "DUK", "EXC", "EIX", "AEP", "PEG", "ED", "CMS", "WEC", "LNT",
    "PNW", "PPL", "AWK", "ATO", "XEL", "EVRG", "UGI", "SWX", "SR", "ES",
    "HES", "MRO", "APA", "FANG", "CTRA", "DVN", "BKR", "HAL", "SLB", "FTI",
    "OXY", "VLO", "PSX", "MPC", "HFC", "DK", "PBF", "CVI", "SUN", "CLMT",
    "CVX", "XOM", "COP", "EOG", "PXD", "MUR", "WMB", "OKE", "KMI", "TRGP",
    "ENLC", "ET", "WES", "DCP", "NGL", "HFC", "DK", "PBF", "CVI", "SUN",
    "CLMT", "CVX", "XOM", "COP", "EOG", "PXD", "MUR", "WMB", "OKE", "KMI"
]

START_DATE = (datetime.now() - timedelta(days=120)).strftime("%Y-%m-%d")
END_DATE = datetime.now().strftime("%Y-%m-%d")


conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Table creation (ensure tables exist before ingest)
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

def fetch_yahoo(symbol, start_date, end_date):
    logger.info(f"Fetching {symbol} from Yahoo Finance")
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(start=start_date, end=end_date)
        logger.info(f"DataFrame for {symbol}: {hist.shape}")
        if hist.empty:
            logger.warning(f"No data returned for {symbol}")
            return None
        records = []
        for date, row in hist.iterrows():
            price = row["Close"]
            market_cap = price * 1e9  # Placeholder, ideally fetch real market cap
            records.append({"symbol": symbol, "date": date.strftime("%Y-%m-%d"), "price": price, "market_cap": market_cap})
        df = pd.DataFrame(records)
        logger.info(f"Rows fetched for {symbol}: {len(df)}")
        return df
    except Exception as e:
        logger.error(f"Exception fetching {symbol}: {e}")
        return None

def ingest_data():
    logger.info("Starting data ingestion...")
    logger.info(f"TOP_STOCKS: {TOP_STOCKS}")
    for symbol in TOP_STOCKS:
        logger.info(f"Processing symbol: {symbol}")
        df = fetch_yahoo(symbol, START_DATE, END_DATE)
        logger.info(f"After fetch_yahoo for {symbol}")
        if df is not None:
            logger.info(f"Fetched dataframe for {symbol}: {df.shape}")
        else:
            logger.warning(f"Fetch returned None for {symbol}")
        if df is not None and not df.empty:
            # Remove duplicates by symbol and date
            df = df.drop_duplicates(subset=["symbol", "date"])
            for _, row in df.iterrows():
                date = row.get("date")
                price = row.get("price")
                market_cap = row.get("market_cap")
                if date is None or price is None:
                    logger.warning(f"Row missing date or price for {symbol}: {row}")
                    continue
                logger.debug(f"Insert: {symbol}, {date}, {price}, {market_cap}")
                cursor.execute("INSERT OR REPLACE INTO daily_stock_data (symbol, date, price, market_cap) VALUES (?, ?, ?, ?)",
                               (symbol, date, price, market_cap))
            logger.info(f"Inserted {len(df)} rows for {symbol}")
        else:
            logger.warning(f"No data for {symbol}")
    logger.info("Finished ingest_data loop.")
    conn.commit()
    logger.info("Data ingestion finished.")

if __name__ == "__main__":
    logger.info('hello from data_acquisition')
    logger.info("Running data acquisition script...")
    ingest_data()
    logger.info("Data acquisition complete.")
