# -*- coding: utf-8 -*-
"""Reusable MySQL market-data fetch helper for the user's read-only DB."""
import os

import MySQLdb
import pandas as pd
import numpy as np

MYSQL_CONFIG = {
    "host": os.environ.get("MYSQL_HOST", "<your-mysql-host>"),
    "port": int(os.environ.get("MYSQL_PORT", "3306")),
    "user": os.environ.get("MYSQL_USER", "<your-mysql-user>"),
    "password": os.environ.get("MYSQL_PASSWORD", ""),
    "database": os.environ.get("MYSQL_DATABASE", "data"),
    "charset": "utf8mb4",
}


def fetch_daily_quote(secu_code: str, columns: str = "Date, Open, High, Low, Close, Volume") -> pd.DataFrame:
    """
    Fetch daily OHLCV for a single SecuCode, ordered by Date ascending.
    Returns a DataFrame with float OHLC and int64 Volume.
    """
    conn = MySQLdb.connect(**MYSQL_CONFIG)
    try:
        cur = conn.cursor()
        sql = f"SELECT {columns} FROM daily_quote WHERE SecuCode = %s ORDER BY Date ASC"
        cur.execute(sql, (secu_code,))
        rows = cur.fetchall()
    finally:
        conn.close()

    col_names = [c.strip() for c in columns.split(",")]
    df = pd.DataFrame(rows, columns=col_names)
    for c in ["Open", "High", "Low", "Close"]:
        if c in df.columns:
            df[c] = df[c].astype(np.float64)
    if "Volume" in df.columns:
        df["Volume"] = df["Volume"].astype(np.int64)
    return df


def fetch_secu_basic(secu_code: str) -> dict:
    """Fetch one row from secu_basic_info as a dict."""
    conn = MySQLdb.connect(**MYSQL_CONFIG)
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM secu_basic_info WHERE SecuCode = %s LIMIT 1", (secu_code,))
        row = cur.fetchone()
        if row is None:
            return {}
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))
    finally:
        conn.close()


def parse_trade_dates(dates: pd.Series) -> pd.Series:
    """Parse integer YYYYMMDD dates, filtering invalid short values."""
    s = dates.astype(str)
    valid = s.str.len() == 8
    return pd.to_datetime(s.where(valid), format="%Y%m%d", errors="coerce")
