# Historical Bars via the data_cli Gateway

Verified 2026-12-23 by direct probe of `data_cli_external` with
`entity=index, action=quote`. This is the route for bulk history — the top-level
index tools are snapshot-oriented.

## Daily (`freq: "daily"`)

- Depth: back to each index's **inception**. No fixed window cap; `start_dt` /
  `end_dt` take any range.
- `limit` defaults to 1000 rows per code; `limit: 0` returns the whole range.
- Verified earliest bars:

| code | earliest bar |
|---|---|
| 000001.SH | 1990-12-19 |
| 399001.SZ | 1991-04-03 |
| 801xxx.SI (SW L1) | 1999-12-30 (801010.SI, 801890.SI 2000-01-04) |
| 000300.SH | 2002-01-04 |
| 000016.SH | 2003-12-31 |
| 000852.SH / 000905.SH | 2004-12-31 |
| 399006.SZ | 2010-05-31 |
| 000688.SH | 2019-12-31 |

- Latest bar returned was T-1 (2026-12-22 on the 2026-12-23 probe).
- Fields exercised: `trade_date` (`YYYYMMDD`), `close`, `pre_close`, `pct_chg`,
  `total_market_cap`, `float_market_cap`, `pb`, `amount`.

## Minute (`freq: "minute"`)

- Granularity is **1-minute only**; no 5m/15m/60m aggregation.
- One `trade_date` per call. `start_time` / `end_time` must span **60 minutes or
  less** (09:30→10:30 accepted, 09:30→10:31 rejected with the gateway's
  `INVALID_REQUEST` help message).
- Bars returned per window: 61 for 09:30–10:30 (both endpoints inclusive), 60
  for 10:31–11:30, 61 for 13:00–14:00, 60 for 14:01–15:00 → **242 bars/day,
  4 calls/day**.
- Depth is much shorter than daily and differs by index family:
  - broad indices (000001.SH, 000300.SH, 399006.SZ …): from **2026-04-07**
  - SW L1 (801010.SI …): from **2025-09-19**
- Before the start of the minute table the two families answer differently:
  SW L1 raises an error (`数据查询失败`), broad indices return an empty list.
  Treat both as "before history starts", not as transient failures.
- Gaps occur inside the covered range (801010.SI 2026-06-01 returned only 10
  morning bars, 10:21–10:30, while the afternoon window was complete). Check
  bar counts rather than assuming a full session.

## Discovering parameters

`data_cli_external` exposes its own help. Call `_admin help` for the entity
list, and `_admin help` with `params: {"entity": "index", "action": "quote"}`
for the full parameter docs, including the `freq` enum:
`minute / daily / weekly / monthly / quarterly / semi_annual / yearly`.
