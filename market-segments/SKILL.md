---
name: market-segments
description: Use when a market has to be cut into 3–5 mutually exclusive chunks before anyone talks about personas — 按什么维度切、边界互斥吗、每块想完成什么任务、那一块现在用什么替代。Projects the existing segment ledger onto a versioned segmentation unit set (S1–S5) distilled from pm-market-research. 触发词：市场怎么分段、客户分几类、分段维度、互斥分段、这块市场怎么切。
---

# market-segments —— 先把市场切成几块，再谈画像

## Overview

`my-pm-skill` 的五个一级 skill 之一。产出的对象是**一组互斥分段及其边界**，不是一个人物画像。

上游是 `pm-market-research` 的 `market-segments`（v2.3.0，MIT），蒸馏为 5 个单元：

| 单元 | 产出 |
|---|---|
| S1 分段维度 | 选定哪个维、排除了哪些维及理由 |
| S2 分段清单 | 3–5 个互斥分段、边界判据、每块体量 |
| S3 分段画像 | 逐段人口/企业属性与决策人 |
| S4 分段任务与痛点 | 逐段 JTBD、阻碍、期望收益 |
| S5 分段产品契合 | 逐段契合度、采纳阻碍、现用替代 |

## 与兄弟 skill 的边界

| 问题 | 找谁 |
|---|---|
| **市场切成几块？** | **本 skill（S 轴）** |
| 其中一块有多大？ | `market-sizing`（Z 轴） |
| 哪一块里最该先抓谁？ | `gtm-layer` G01 客户剖面 |
| 先打哪一块？ | `gtm-layer` G02 滩头市场 |
| 这块里对手是谁？ | `competitor-analysis`（K 轴） |

**与 G01 最易混**：分段讲**互斥**（一个人只能落一块），ICP 讲**优先**（多块里选一块）。顺序是 S → Z → G02 → G01。合并两者会让「段数」和「一个画像」挤在同一列覆盖率里。

## Quick Reference

| 产物 | 路径 | 规则 |
|---|---|---|
| 单元集 | `axis.yaml` | 只由人改 |
| 上游来源台账 | `references/source-ledger.md` | 含与 G01 的边界表 |
| 投影台账 | `memory/ledger.jsonl` | 只追加 |
| 提案 | `proposals/S-NNN-日期.md` | 引擎生成 |
| 版本记账 | `memory/evolution-log.md` | 每次 bump 必写 |
| 交付物 | `deliverables/<scope>/<scope>_segmentation.md` | 必须写明针对哪一版 S 单元集 |

## 怎么跑

```bash
python ../my-pm-skill/scripts/axis_engine.py . --lint
python ../my-pm-skill/scripts/axis_engine.py . --dry-run
python ../my-pm-skill/scripts/axis_engine.py .
```

引擎全家族共用，位于 `../my-pm-skill/scripts/axis_engine.py`。

## 投影规则

1. 一个段在本轴最多一条投影；跨轴不互斥。
2. `facet` 必填。`S2` 只有 1 条看不出「段数」和「互斥边界」孰缺。
3. `strong` 才计入覆盖率。
4. `stance: promotional` 禁止投影。
5. 未投影段按 move 分组列出，作为 `add` 候选池。

## 本轴在首批语料上的实测空洞

Halo 三篇（87 段）投影 11 条，暴露三处：

- **S2 只有 `boundary` 1 条 weak，`count` 与 `size` 全零**。原文从头到尾只点出「高净值/家办」一块，**从未给段数，也从未给每块占比**。也就是说它没有分段，只是指定了服务对象。
- **S4 的 `jtbd` 与 `gain` 全零，只有 3 条 `pain`**。与 `gtm-layer` G01 的 `jtbd` 零覆盖完全同向——两轴独立投影，得出同一结论，说明这不是分类法的问题，是语料确实没写客户要完成什么。
- **S3 只有 1 条 `firmo`，`demo` 与 `decision_maker` 全零**。B2B 到私行这个层级，谁签字是常识性缺口。

三条在独立来源 ≥3 前不构成 demote 依据。

## 铁律

1. `axis.yaml` 只由人改。
2. `memory/ledger.jsonl` 只追加。
3. `stance: promotional` 禁止投影。
4. 分段必须互斥：写不出「一个人为何只落在这一块」的判据，`S2.boundary` 记为未覆盖。
5. 段数不在 3–5 之间时，`S2.count` 记为异常并在交付物里说明原因，不许凑数。
6. 阈值按独立 `group` 计；独立来源 < 3 时提案一条都不产生。
7. 本轴不许触发 `units.yaml` 或任何其他轴的变化。

## Red Flags

- 交付物写「高净值客户」，但没有任何一条 `S2.boundary` 投影。
- 用分段结论直接替代 ICP，跳过 `gtm-layer` G01。
- `S4.jtbd` 全零却在写「该段的核心任务是……」。
- `axis.yaml` 改了但 `evolution-log.md` 没记录。
