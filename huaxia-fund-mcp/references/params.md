# Parameter Conventions

Exact schema per tool comes from `tools/list` at connect time. Conventions below
are what the field test (2026-12-22) actually exercised.

## Index quote / valuation
- index identifier: accepts mainstream CSI/CNINDEX/SW codes and common names
  (沪深300, 中证500, 创业板指, 科创50, 红利指数 tested)
- no date param for the live quote: returns current session snapshot
- batch valuation compare: pass a list, max 5; the 6th silently returns empty

## Stock-to-index reverse lookup
- input: list of stock names/codes (tested with 5)
- output per index: matched stocks, per-stock weight %, combined overlap
  weight %, valuation tag
- filters worth applying downstream: combined weight >= 30% AND hit count >= 3
  (kills single-stock-concentration false positives)

## Correlation matrix
- input: list of indices
- output: pairwise ~3yr return correlation; cross-asset pairs matter
  (科创50 x 红利 ~= 0.04 in test — the only real diversifier among
  mainstream broad indices, which cluster at 0.8–0.9)

## Shenwan sectors
- no required param; returns all 31 SW L1 industries in one shot
- fields: PE, PB, ROE, rolling net-profit growth

## REITs (via data_cli)
- list: no param, full market
- filters downstream: asset class, P/NAV band, dividend metrics
- freshness: prior trading day

## Portfolio backtest
- create portfolio: MUST include a cash allocation (any %), else system error
- subsequent steps: report-period query -> daily returns -> risk radar

## Docs
- research search: keyword + optional time window (tested: mid-Dec 2026
  compute-power reports retrievable by date)
- read tool returns full-text abstract

## Historical bars (data_cli_external, entity=index, action=quote)
- `index_codes`: list of codes (000001.SH, 000300.SH, 801010.SI …)
- `freq`: `minute / daily / weekly / monthly / quarterly / semi_annual / yearly`
- daily: `start_dt` / `end_dt` as `YYYY-MM-DD`, `limit` default 1000 per code,
  `limit: 0` for the full range
- minute: `trade_date` as `YYYY-MM-DD` (one per call), `start_time` / `end_time`
  as `HH:MM` spanning 60 minutes or less
- full parameter docs: `data_cli_external` `_admin help` with
  `params: {"entity": "index", "action": "quote"}`
