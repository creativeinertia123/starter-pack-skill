# 单元集进化日志

每次 `units/units.yaml` 版本 bump 记一条：改了什么、依据哪份提案、涉及哪些观测。
只追加。

## v1.0.0 · 2026-11-13 · seed 导入

- 变更：新建单元集，从外部只读参照 `C:/work/gt/OptionApp/min_fractionable_unit/ori_framework_for_mapping/README.md` 导入四单元（U1 询价：下单 / U2 盯市：行情和资讯 / U3 执行：成交记录 / U4 导航信息）。
- 性质：**单产品归纳的初始假设**，`status: unvalidated`，未经任何跨产品验证。
- 依据：无提案。本次不是进化，是初始化。
- 待办：跑 v1 跨产品验证（`memory/observations.jsonl` 灌满 16 家产品后执行 `evolve.py`），确认四单元是否全部幸存。
- 写入边界：外部项目目录全程只读，本次未发生任何写入。
