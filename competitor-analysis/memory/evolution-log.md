# competitor-analysis 轴进化日志

每次 `axis.yaml` 版本 bump 记一条。只追加。

## v0.1.0 · 2026-11-14 · import（外部框架引入）

- 变更：新建 K 轴，5 单元 / 15 facet。
- 上游：`pm-market-research` → `skills/competitor-analysis`，v2.3.0，Paweł Huryn，MIT。
- 引进方式：**distill**。未复制上游文件。
- 上游是「3 横截面块 + 每家 5 块 + 定位建议」→ 按**对象**重组为 5 单元，不按「每家一单元」。
  若按对手拆单元，单元数会随对手数膨胀，而 `output_object`（强弱/模式）在对手之间是同一个。
- 丢弃项：「web search 找 5 家」执行指示、12–18 个月时间视野、份额估算方法（与 Z2 重复）、Further Reading。
- 改动上游一处：把 Best Practices 里的「多源验证」升为 K3 的必填 `evidence` facet。
- 依据：无提案。初始化。
- 性质：**import 即 unvalidated**，独立来源数 1。
- 门禁：独立来源 1 < 3，提案 0 条。
- 投影：87 段中 21 条（strong 15 / weak 6），未投影 66 段。是本家族目前证据最厚的一个轴。

## 与 `gtm-layer` G05 的分工（本次最重要的决定）

不合并。本轴给产品「该占哪块空白」，G05 给销售「客户说他们更便宜怎么答」。
两套东西在上游就是同一位作者的两个 skill（`pm-market-research/competitor-analysis` 与 `pm-go-to-market/competitive-battlecard`），本就分工不同，蒸馏后保持，未因「都是竞品」而合并。

## 首批语料暴露的四处空洞（Observation，不构成提案）

1. **K2 名册 6 条 strong，份额只有 2 条。** 能列名字，不能排序。
2. **K3 `evidence` 只有 1 条**（C-014 作者实测 Numerix 与 Halo 报价差异很小），且无样本量、日期、价差。其余强弱全是定性。
3. **K4 `pricing` 与 `stage` 各 1 条 weak。** 讲了 9 家对手，没有一家给过完整费率表——竞品商业模式基本空白。
4. **K5 `white_space` 与 `avoid` 全零。** 差异化机会一段只写了「Halo 向高标准看齐」，没写「哪里没人做」。

## 待办

- 独立来源 ≥3 再跑引擎。
- K4 若第二批仍全弱，考虑把 `pricing` 与 `stage` 拆出去并入 `market-sizing` Z 轴（费率本质是价格锚），而非留在竞品轴。
