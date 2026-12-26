# Known Bugs & Workarounds (verified 2026-12-22)

1. Portfolio backtest: pure-fund portfolio -> system error. Fix: include a
   cash leg. Suspected restricted/beta on the public no-auth channel.
2. Valuation percentile inverted on the index-valuation interface: raw value =
   "% of past 5y days lower than today". Higher = cheaper. Use official tag or
   `100 - value`. Other interfaces use conventional direction; the two sum to 100.
3. Batch valuation compare silently caps at 5 indices. No error, empty result.
   Chunk at 5.
4. Backtest payloads are large; scope date ranges.
5. Research corpus lags paid terminals; fine for context, not for same-day.
6. Newly launched service; expect schema drift. Re-run tools/list each session.
7. Minute bars: one `trade_date` per call and a 60-minute window ceiling — a
   09:30→10:31 span is rejected. Full day = 4 calls (242 bars).
8. Minute history is short and family-dependent: broad indices from 2026-04-07,
   SW L1 from 2025-09-19. Earlier dates return an error (`数据查询失败`) for
   SW L1 and an empty list for broad indices — not a transient failure.
9. Minute series can have gaps inside the covered range; verify bar counts.
