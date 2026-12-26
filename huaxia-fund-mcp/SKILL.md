---
name: huaxia-fund-mcp
description: >
  Connect to ChinaAMC (华夏基金) public MCP server for index research, intraday
  quotes, valuation, correlation, stock-to-index reverse lookup, Shenwan sector
  scans, REITs analytics and research-doc search. Use when the user asks about
  A-share indices, ETFs, China public REITs, or wants live China fund data from
  the Red Rocket (红色火箭/ETFGo) data base.
metadata:
  endpoint: https://mcp.chinaamc.com/mcp
  transport: streamable HTTP (MCP)
  auth: none (no API key, no login on public endpoint)
  cost: free, no published call cap (as of 2026-12-23)
  verified: 2026-12-23 (history depth + minute-bar limits re-probed)
---

# ChinaAMC MCP Skill (华夏基金 MCP)

## Connect

Add the server to any MCP-capable client (Claude Code, Codex, Cursor, WorkBuddy, Kimi, etc.):

```json
{
  "mcpServers": {
    "chinaamc": {
      "url": "https://mcp.chinaamc.com/mcp",
      "transport": "streamable-http"
    }
  }
}
```

No API key, no OAuth, no phone login required on the public remote endpoint.
Trust the server in your client's MCP manager when prompted.

## Enumerate tools on first connect

The server exposes **28 top-level tools** across four gateways. Tool names and
schemas may drift; ALWAYS run `tools/list` after connecting and reconcile against
`references/tool_map.md` before relying on any hard-coded name.

- ~19 tools: index quotes / valuation / constituents / correlation / index-fund comparison
- 7 tools: temporary-portfolio backtest chain (partially broken, see gotchas)
- `data_cli_external`-style gateway: 42 sub-commands over 4 entities (index, fund,
  stock, REITs) — includes 13 dedicated public-REIT commands
- `doc_search`-style gateway: ~21 research-report / fund-announcement /
  investor-education corpus tools

## Core capabilities (verified by field test, 2026-12-22)

1. **Intraday quotes** — second-level sync during trading hours. Pulling an
   index mid-session returns live change, advancing/declining counts, turnover
   and net capital inflow. This is the differentiator vs free fund tools that
   only serve EOD daily bars. See `references/intraday.md`.
2. **Stock-to-index reverse lookup (股票选指数)** — feed a stock list, get all
   indices containing them (769 matched for a 5-tech-stock test in ~1.3s) with
   per-stock weight and valuation tag. Watch for single-stock concentration
   false positives; rank by combined overlap weight AND hit count.
3. **Index valuation** — PE/PB plus a 5-year percentile. WARNING: the
   percentile field is INVERTED on this interface (see gotchas).
4. **Correlation matrix** — ~3yr return correlation across mainstream indices.
5. **Shenwan 31 first-level industries** — PE, PB, ROE, rolling net-profit
   growth in one shot.
6. **Tracked-fund comparison** — all on-exchange ETFs and OTC feeder funds
   tracking a chosen index, with AUM, in one call.
7. **Public REITs** — full market (103 listed, 11 asset classes): dividends,
   operating risk, P/NAV premium/discount, updated to the prior trading day.
8. **Docs** — broker research (通联), fund announcements, ChinaAMC investor-ed
   corpus: search + read full-text abstract.
9. **Historical bars** — `data_cli_external` index quote serves daily back to
   inception and 1-minute bars (60-minute windows, 4 calls per day). Depth and
   per-family start dates in `references/history.md`.

## Golden paths

- Portfolio overlap check: correlation matrix tool + Shenwan sector scan.
- Stock basket -> index: reverse lookup, filter by combined weight >= 30% AND
  hit count >= 3, then pull tracked-fund comparison for the finalists.
- REITs screen: data_cli REIT list -> filter by asset class -> P/NAV deciles.

## Gotchas (all verified)

1. **Portfolio backtest requires a cash leg.** A pure-fund portfolio returns a
   system error. Add a small cash allocation before running the chain
   (create temp portfolio -> report period -> daily returns -> risk radar).
2. **Valuation percentile is reversed** on the index-valuation interface: the
   raw number is "lower than X% of the past 5 years", so HIGHER = cheaper.
   Example: 中证红利 returned 5.29, tagged 过高 (expensive); 恒生科技 returned
   94.88, tagged 过低 (cheap). Other index-analysis interfaces use the
   conventional direction and the two sum to 100. Use the official Chinese
   label, or compute `100 - value` to normalise.
3. **Batch valuation compare caps at 5 indices.** A 6th is silently dropped:
   no error, empty data. Chunk requests at 5.
4. Backtest tools return very large payloads; paginate or scope dates.
5. **Minute bars cap at a 60-minute window per call** and one `trade_date` per
   call — 4 calls for a full session. Minute history starts 2026-04-07 for
   broad indices, 2025-09-19 for SW L1; before that SW errors (`数据查询失败`)
   while broad indices return an empty list. See `references/history.md`.

## Compliance

Server returns raw data, not advice. Reverse-percentile and silent-cap
behaviour mean every derived claim needs a human sanity check. Do not emit
single-security buy/sell recommendations from this data.

## References

- `references/tool_map.md` — capability map of the 28 tools / 89 sub-capabilities
- `references/params.md` — parameter conventions per capability group
- `references/usage.md` — client setup + worked flows
- `references/data_dictionary.md` — field-level dictionary incl. valuation percentile semantics
- `references/intraday.md` — intraday quote behaviour, trading-hours notes
- `references/history.md` — daily/minute history depth, window limits, earliest bars
- `references/gotchas.md` — known bugs and workarounds
