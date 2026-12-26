# Usage

## 1. Client setup

Claude Code / Codex / Cursor / WorkBuddy all accept the URL directly:

```json
{ "mcpServers": { "chinaamc": { "url": "https://mcp.chinaamc.com/mcp" } } }
```

No key, no login. Trust the server when the client prompts.
In 豆包工作, the same base is exposed as MCP Apps with interactive cards
(大盘分析 / 指数分析 / 股票选指数) instead of raw JSON.

## 2. Reconcile tools

Run `tools/list`, compare with `references/tool_map.md`. The article-verified
count is 28 tools / 89 sub-capabilities; expect drift.

## 3. Worked flows

Flow 1 — basket overlap check (2 calls):
1. correlation matrix on the user's index holdings
2. Shenwan sector scan
Read: if everything correlates 0.8+, only cross-asset legs (e.g. dividend vs
growth) diversify.

Flow 2 — stock basket to buyable product (2-3 calls):
1. reverse lookup with the stock list -> filter combined weight >= 30%,
   hit count >= 3
2. tracked-fund comparison on finalists -> ETF + feeder + AUM table

Flow 3 — REITs screen (2 calls):
1. data_cli REIT full-market list
2. downstream filter by asset class + P/NAV decile; freshness = prior day

Flow 4 — intraday pulse (1 call during session):
index quote -> live change, advance/decline, turnover, net inflow.
See `references/intraday.md`.

Flow 5 — research backdrop:
doc_search keyword + date window -> read abstracts. Good for industry context,
not same-day terminal replacement.

Flow 6 — history pull (data_cli_external, entity=index, action=quote):
daily: `freq=daily`, `start_dt`/`end_dt`, `limit=0` for the full range.
minute: `freq=minute`, one `trade_date`, `start_time`/`end_time` ≤60 minutes
(4 calls for a full day). Depth and start dates in `references/history.md`.
