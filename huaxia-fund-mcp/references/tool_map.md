# Tool Map — ChinaAMC MCP (verified 2026-12-22)

Server: https://mcp.chinaamc.com/mcp (etfgo v4.0.2). 28 top-level tools.
Always confirm against a live `tools/list` — names may drift.

## Group A — Index analysis (~19 tools)

| Capability | What it returns |
|---|---|
| Index quote (intraday) | live price, change, advancing/declining counts, turnover, net inflow |
| Index valuation | PE, PB, 5-yr percentile (INVERTED — see gotchas), official cheap/expensive tag |
| Valuation batch compare | up to 5 indices per call (6th silently dropped) |
| Constituents | full weight list of an index |
| Stock-to-index reverse lookup | all indices containing given stocks, per-stock weight, valuation tag |
| Correlation matrix | ~3yr return correlation, multi-index |
| Shenwan 31 industries | PE, PB, ROE, rolling net-profit growth per SW L1 industry |
| Tracked-fund comparison | all ETFs + OTC feeders tracking an index, with AUM |

## Group B — Portfolio backtest (7 tools, partially broken)

create temp portfolio -> query report period -> daily return curve ->
5-dimension risk radar. REQUIRES a cash leg; pure-fund portfolios error out.

## Group C — data_cli gateway (42 sub-commands, 4 entities)

Entities: index, fund, stock, REITs. REITs alone has 13 sub-commands:

Index quote is the history workhorse: `freq` covers minute through yearly,
daily reaches back to inception, minute is 1-minute bars in ≤60-minute windows.
See `references/history.md`.

REITs detail:

- full-market list (103 listed as of 2026-12-22, 11 asset classes:
  产业园 21, 高速公路 15, 能源 13, 仓储物流 12, 消费 12, 租赁住房 11,
  商业 11, 水利 2, 生态环保 2, 数据中心 2, 供热 2)
- dividend detail
- operating risk metrics
- P/NAV premium/discount (81 with valid P/NAV in test), prior-trading-day freshness

## Group D — doc_search gateway (~21 tools)

- broker research search (通联 corpus) + read/abstract tool
- fund announcement search + read
- ChinaAMC investor-education corpus search
Research freshness: recent but not same-day vs paid terminals.
