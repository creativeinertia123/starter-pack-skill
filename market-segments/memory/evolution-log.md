# market-segments 轴进化日志

每次 `axis.yaml` 版本 bump 记一条。只追加。

## v0.1.0 · 2026-11-14 · import（外部框架引入）

- 变更：新建 S 轴，5 单元 / 14 facet。
- 上游：`pm-market-research` → `skills/market-segments`，v2.3.0，Paweł Huryn，MIT。
- 引进方式：**distill**。未复制上游文件。
- 上游是「5 步 + 每段 7 块」清单 → 7 块按对象重组为 S3/S4/S5，维度与清单各成 S1/S2。
- 丢弃项：Step 5「Opportunity Assessment」的增长率与竞争强度（与 Z4、K1 重复，同一判据不许属两个轴）、Segment Name 命名建议、Best Practices 5 条、Further Reading。
- 依据：无提案。初始化。
- 性质：**import 即 unvalidated**，独立来源数 1。
- 门禁：独立来源 1 < 3，提案 0 条。
- 投影：87 段中 11 条（strong 7 / weak 4），未投影 76 段。

## 与 `gtm-layer` G01 的边界（本次最重要的决定）

不合并。分段讲**互斥**（一人只落一块），ICP 讲**优先**（多块里选一块）。顺序 S → Z → G02 → G01。
合并会让「段数」与「一个画像」挤在同一列覆盖率里。边界表见 `references/source-ledger.md` 第四节。

## 首批语料暴露的三处空洞（Observation，不构成提案）

1. **S2 的 `count` 与 `size` 全零，只有 `boundary` 1 条 weak。** 原文从头到尾只点出「高净值/家办」一块，从未给段数，也从未给每块占比——它没有分段，只是指定了服务对象。
2. **S4 的 `jtbd` 与 `gain` 全零，只有 3 条 `pain`。** 与 `gtm-layer` G01 的 `jtbd` 零覆盖**同向**：两轴独立投影得出同一结论，说明不是分类法问题，是语料确实没写客户要完成什么。这是本家族第一次出现跨轴互相印证。
3. **S3 只有 1 条 `firmo`，`demo` 与 `decision_maker` 全零。** 卖到私行这一层，谁签字是常识性缺口。

## 待办

- 独立来源 ≥3 再跑引擎。
- 若第二批语料仍无 `count`/`size`，可考虑把 S2 拆成「段数决策」与「段体量」两个单元。
