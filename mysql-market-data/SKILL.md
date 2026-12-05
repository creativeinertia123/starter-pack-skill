---
name: mysql-market-data
description: |
  Fetch securities market data from the user's MySQL database (read-only account).
  Provides a reusable connection helper and daily-quote fetch pattern for any SecuCode.
metadata:
  version: "1.0.0"
---

# MySQL Market Data Fetch

Use this skill whenever a task needs to pull OHLCV or basic-info data for one or more securities from the user's MySQL market-data server.

## Connection parameters

```python
import os

MYSQL_HOST = os.environ.get("MYSQL_HOST", "<your-mysql-host>")
MYSQL_PORT = int(os.environ.get("MYSQL_PORT", "3306"))
MYSQL_USER = os.environ.get("MYSQL_USER", "<your-mysql-user>")
MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.environ.get("MYSQL_DATABASE", "data")
MYSQL_CHARSET = "utf8mb4"
```

This is a **read-only** account. Do not attempt writes.

## Reusable helper

Copy the following function into the script, or import it if a shared helper file exists in the workspace.

```python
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
```

## Date handling

`daily_quote.Date` is an integer `YYYYMMDD`. Valid rows have 8 digits; some rows contain placeholder values such as `2026`. Parse and filter like this:

```python
def parse_trade_dates(dates: pd.Series) -> pd.Series:
    s = dates.astype(str)
    valid = s.str.len() == 8
    return pd.to_datetime(s.where(valid), format="%Y%m%d", errors="coerce")
```

## Common table schema

- `daily_quote`: `Date`, `SecuCode`, `SecuName`, `Open`, `High`, `Low`, `Close`, `PreClose`, `Volume`, `Amount`, ...
- `secu_basic_info`: `InnerCode`, `SecuCode`, `SecuName`, `Exchange`, `ListedDate`, ...

Column names are **case-sensitive** in MySQL on this server (e.g. use `SecuCode`, not `secu_code`).

## Example usage

```python
from fetch_mysql import fetch_daily_quote

df = fetch_daily_quote("01138.HK")
print(len(df), "daily rows")
```
