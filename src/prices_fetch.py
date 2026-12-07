import sqlite3
import pandas as pd
import yfinance as yf

from pathlib import Path
from time import sleep


# A. Parameters
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "portfolio.db"

START_DATE = "2016-01-01"


# B. Connect to database
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")

try:

    assets = pd.read_sql_query(
        "SELECT ticker FROM assets ORDER BY ticker",
        conn
    )

    print("Total stocks:", len(assets))


    # C. Create prices table
    conn.execute("""
    CREATE TABLE IF NOT EXISTS prices (
        date TEXT NOT NULL,
        ticker TEXT NOT NULL,
        open REAL,
        high REAL,
        low REAL,
        close REAL,
        volume INTEGER,
        PRIMARY KEY (ticker, date),
        FOREIGN KEY (ticker) REFERENCES assets(ticker)
    )
    """)


    # D. Download historical prices
    for ticker in assets["ticker"]:

        symbol = ticker + ".BK"

        # Check latest date in database
        result = conn.execute(
            "SELECT MAX(date) FROM prices WHERE ticker = ?",
            (ticker,)
        ).fetchone()

        last_date = result[0]

        # Determine download starting date
        if last_date is None:
            download_start = START_DATE
        else:
            download_start = last_date

        print("Downloading:", symbol, "| From:", download_start)

        try:
            hist = yf.Ticker(symbol).history(
                start=download_start,
                auto_adjust=True,
                actions=False
            )

        except Exception as e:
            print("Download error:", symbol, "|", e)
            continue

        if hist.empty:
            print("No new data:", symbol)
            continue

        if hist.index.tz is not None:
            hist.index = hist.index.tz_localize(None)


        # E. Transform data
        rows = []

        for date, row in hist.iterrows():

            rows.append((
                date.strftime("%Y-%m-%d"),
                ticker,
                None if pd.isna(row["Open"]) else float(row["Open"]),
                None if pd.isna(row["High"]) else float(row["High"]),
                None if pd.isna(row["Low"]) else float(row["Low"]),
                None if pd.isna(row["Close"]) else float(row["Close"]),
                None if pd.isna(row["Volume"]) else int(row["Volume"])
            ))


        # F. Insert into SQLite
        conn.executemany("""
            INSERT OR REPLACE INTO prices (
                date, ticker, open, high, low, close, volume
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, rows)

        # Commit each ticker
        conn.commit()

        print("Saved:", symbol, "| Records:", len(rows))

        sleep(0.3)


    print("All downloads completed.")

finally:
    conn.close()
