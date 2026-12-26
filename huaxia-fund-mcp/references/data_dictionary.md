# Data Dictionary

## Index quote snapshot (intraday)
| field | meaning |
|---|---|
| price / change / pct_chg | last, absolute and % change, session-to-date |
| advancing / declining | count of up vs down constituents, live |
| turnover (成交额) | session cumulative turnover |
| net inflow (资金净流入) | session net capital flow |

## Valuation
| field | meaning |
|---|---|
| PE / PB | point-in-time multiples |
| percentile (5-yr) | REVERSED on the index-valuation interface: value = % of past-5y days the index was LOWER than today. Higher = cheaper. Normalise as `100 - value`. The official Chinese label and free-text description are self-consistent; the tool doc string is wrong. |
| official tag | 过高 / 偏高 / 适中 / 偏低 / 过低 — trust this |

Verified examples (2026-12-22): 中证红利 PE 8.9, raw 5.29 -> 过高;
恒生科技 PE 17.5, raw 94.88 -> 过低; 沪深300 raw 32.35 on one interface vs
67.65 on another (sum to 100).

## Reverse lookup result
| field | meaning |
|---|---|
| index name / code | matched index |
| matched stocks | subset of input stocks present in the index |
| weight % per stock | constituent weight |
| combined overlap % | sum of matched weights — NOT a diversification score; check hit count too |
| valuation tag | same official tag as valuation interface |

## Correlation matrix
Pairwise ~3yr return correlation, 1.00 diagonal. Broad-index block clusters
0.80-0.90; 红利 x 科创50 ~= 0.04 in test.

## Shenwan sectors (31 L1)
PE, PB, ROE, rolling net-profit growth per industry.

## REITs
| field | meaning |
|---|---|
| asset class | 11 classes, see tool_map |
| dividend detail | distribution history |
| operating risk | operational metrics/risk flags |
| P/NAV | price vs net asset value; premium > 0, discount < 0; 81/103 valid in test; prior-trading-day freshness |

## Docs
research abstracts (通联), fund announcements, investor-ed corpus; keyword +
date-window search.
