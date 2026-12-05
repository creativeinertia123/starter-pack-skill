---
name: market-sizing
description: Use when a number about market size has to be trusted — TAM/SAM/SOM 三档怎么拆、口径是收入还是数量、自上而下与自下而上对不上怎么办、这些数字建立在哪些假设上。Projects the existing segment ledger onto a versioned sizing unit set (Z1–Z5) distilled from pm-market-research. 触发词：市场多大、TAM/SAM/SOM、体量口径、市场规模怎么算、这个数字可靠吗。
---

# market-sizing —— 体量怎么算、口径对不对

## Overview

`my-pm-skill` 的五个一级 skill 之一。专门干一件事：**把「市场规模」从一句口号变成可被反驳的估计**。

上游是 `pm-market-research` 的 `market-sizing`（v2.3.0，MIT），蒸馏为 5 个单元：

| 单元 | 产出 |
|---|---|
| Z1 市场界定 | 带地理/客群/产品三重边界的市场定义 |
| Z2 体量三档 | TAM/SAM/SOM 数值与各自口径 |
| Z3 双算对账 | 自上而下 vs 自下而上的差额归因与采信值 |
| Z4 增长与驱动 | 增速区间与驱动因子 |
| Z5 假设与风险 | 编号假设表与逐条置信度 |

## 与兄弟 skill 的边界

| 问题 | 找谁 |
|---|---|
| 市场切成几块？ | `market-segments`（S 轴） |
| **这块市场有多大、口径对不对？** | **本 skill（Z 轴）** |
| 先打哪一块？ | `gtm-layer` G02 滩头市场 |
| 对手是谁、强在哪？ | `competitor-analysis`（K 轴） |
| 怎么收费、对方怎么收费？ | `gtm-layer` G06 消息与度量 / `competitor-analysis` K4 |

**Z2 与 G02 最易混**：G02 的 `winnable` facet 会用到体量，但 G02 问的是「选哪块」，体量只是四判据之一；本 skill 问的是「体量本身算不算得住」。`gtm-layer` 引用 Z 的结论，不重复算。

## Quick Reference

| 产物 | 路径 | 规则 |
|---|---|---|
| 单元集（唯一真相） | `axis.yaml` | 只由人改，带 `version` / `status` |
| 上游来源台账 | `references/source-ledger.md` | 版本、许可证、5 块映射、丢弃了什么 |
| 投影台账 | `memory/ledger.jsonl` | 只追加 |
| 提案 | `proposals/Z-NNN-日期.md` | `axis_engine.py` 生成 |
| 版本记账 | `memory/evolution-log.md` | 每次 bump 必写 |
| 交付物 | `deliverables/<scope>/<scope>_sizing.md` | 必须写明针对哪一版 Z 单元集 |

## 怎么跑

```bash
python ../my-pm-skill/scripts/axis_engine.py . --lint       # 校验（跨层 + import 审计）
python ../my-pm-skill/scripts/axis_engine.py . --dry-run    # 覆盖率快照
python ../my-pm-skill/scripts/axis_engine.py .              # 落盘提案
python ../my-pm-skill/scripts/axis_engine.py --self-test    # 引擎自检（17 项）
```

引擎是**全家族共用的一份**，位于 `../my-pm-skill/scripts/axis_engine.py`。本 skill 只提供 `axis.yaml` 与台账。

## 投影规则

输入是 `../detail-research/memory/segments.jsonl`（段台账）。

1. 一个段在本轴最多一条投影。同一段也出现在 `gtm-layer` 里是允许的——**跨轴不互斥**，同轴内才互斥。
2. `facet` 必填。单元级覆盖率没有诊断力：`Z2` 有 3 条看不出 `som` 零覆盖，facet 级才看得出。
3. `strong` = 原文直接给出该要素；`weak` = 需一步推理或只是旁证。只有 `strong` 计入覆盖率。
4. `stance: promotional` 的段禁止投影（硬错误）。
5. 未投影段不报错，按 move 分组列出，作为 `add` 的候选池。

## 本轴在首批语料上的实测空洞

Halo 三篇（87 段）投影 8 条后，暴露两处结构性空洞：

- **Z3 双算对账 零覆盖**。原文给了全球 3 万亿、美国 4000 亿、巴西 1 亿三个数字，但**从不做对账**。其中美国+巴西=4001 亿，与全球 3 万亿差两个数量级，来源与口径都没交代。这正是本轴存在的理由。
- **Z5 假设与风险 零覆盖**。全部体量数字都没有来源、基年、置信度。`A-022` 甚至连「美国市场还是全球市场」都没说。

这两条在独立来源数 ≥3 之前**不构成 demote 依据**，只记作语料缺口。

## 铁律

1. `axis.yaml` 只由人改。引擎只读。
2. `memory/ledger.jsonl` 只追加。
3. `stance: promotional` 的段禁止投影。
4. 体量数字必须带口径（收入/数量、币种、年度/存量）。填不出 `Z2.unit` 的数字不算体量估计。
5. 只有单算没有对账的体量，`Z3` 记为覆盖不足，不许在交付物里当既成事实。
6. 阈值按独立 `group` 计；独立来源 < 3 时提案一条都不产生。
7. 本轴不许触发 `product-research/units/units.yaml` 与任何其他轴的变化。

## Red Flags

- 一个体量数字在交付物里出现，但 `Z2.unit` 没有对应投影。
- `Z3` 零覆盖却在写「市场规模约 X」。
- `axis.yaml` 改了但 `memory/evolution-log.md` 没记录。
- 出现 `Z6` 却没有对应的上游输出块来源。
