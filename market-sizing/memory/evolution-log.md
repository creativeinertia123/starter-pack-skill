# market-sizing 轴进化日志

每次 `axis.yaml` 版本 bump 记一条：改了什么、依据哪份提案、涉及哪些段。只追加。

## v0.1.0 · 2026-11-14 · import（外部框架引入）

- 变更：新建 Z 轴，5 单元 / 12 facet。
- 上游：`pm-market-research` → `skills/market-sizing`，v2.3.0，Paweł Huryn，MIT。
- 引进方式：**distill**。未复制上游文件。
- 上游是「7 步 + 7 块输出」的流程清单，不是类型集 → **按块拆单元**（与 `gtm-layer` 的按型拆不同，理由记在 `references/source-ledger.md` 第二节）。
- 丢弃项：Market Summary Table（排版）、Best Practices 10 条（提示语）、web search 指示、Further Reading。
  其中两条 Best Practices 升格为 facet：双算交叉验证 → Z3 的存在理由；标注估计 vs 数据 → Z5 `assumption`。
- 改动上游一处：新增 `Z2.unit`（计价口径）facet，上游只把它放在 Best Practices 里。
- 依据：无提案。本次是初始化。
- 性质：**import 即 unvalidated**，独立来源数 1（三篇 Halo 同 group）。
- 门禁：引擎判定「独立来源数 1 < 3，五类提案一条都不产生」，提案 0 条。
- 投影：87 段中 8 条（strong 7 / weak 1），未投影 79 段。

## 首批语料暴露的两处空洞（Observation，不构成提案）

1. **Z3 双算对账 零覆盖。** 原文给了全球 3 万亿（A-013）、美国 4000 亿 + 巴西 1 亿（B-030）、2016 年销 495.6 亿（A-022）三组数，从不做对账。美国+巴西 = 4001 亿，与全球 3 万亿差两个数量级，来源与口径均未交代。
2. **Z5 假设与风险 零覆盖。** 全部体量数字无来源、无基年、无置信度。A-022 连「美国市场还是全球市场」都没说。

这两条同时是语料缺口与本轴存在的理由——本轴就是为抓这一类问题建的。

## 待办

- 独立来源 ≥3 后再跑引擎，届时 Z3/Z5 的零覆盖才可作为 demote 或 split 依据。
- 上游升级：只比对输出块清单，不看散文。
