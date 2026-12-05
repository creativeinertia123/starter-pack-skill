---
name: gtm-layer
description: Use when a product benchmark has to answer market-side questions — 卖给谁、先打哪块市场、靠哪条渠道、有没有增长回路、对位材料怎么打 — rather than only product-internal capability. Projects the existing segment ledger onto a versioned GTM unit set distilled from pm-go-to-market, and grows that set from evidence only. 触发词：GTM 层、市场进入单元、滩头怎么选、ICP 有没有证据、把 GTM 接进对标、这套拆解在市场上站不站得住。
---

# GTM Layer —— 第三轴：市场进入要素

## Overview

前两层都在看产品本身：

- `../product-research/`（第一轴 `U1–U4`）：产品**内部**业务对象怎么流转。冻结。
- `../detail-research/`（第二轴 `M01–M12`）：源文作者的**论证动作**。进化。

缺的是向外看：这套东西卖给谁、先打哪块、靠什么长大。本层是第三轴 `G01–G06`，**同一个段台账的第三次投影**。

三轴同构，都是四字段身份证 `question / input_object / output_object / downstream`。这是「框架保持一致」。
第三轴像第二轴一样带版本、走 merge/split/add/demote、只由人改、只追加台账、样本不足不下判定。
额外多一类变更 `import`——因为它的内容来自外部框架。

## 写入边界（硬约束）

```
~/.agents/skills/gtm-layer/
```

- `../product-research/units/units.yaml` 与 `../detail-research/memory/*.jsonl` **全程只读**。
- G 单元**不许**并进 `units.yaml`。混入会让 U 的覆盖率分母被市场要素污染，见 `references/gtm-unit-signature.md` 第一节。
- 本层的第一轴写入只有 `memory/evolution-log.md`。

## When to Use

- 对标要回答市场侧问题，而只做功能对比回答不了。
- 判断一份语料在市场侧覆盖到哪、缺哪。
- 要引进或升级一个外部 PM 框架，且必须留痕（`import` 变更）。
- 交付物需要「滩头/ICP/渠道/回路/对位」的段级证据，而不是读后感。

When NOT to use:

- 只问产品有没有某个功能 → 走第一轴。
- 只问文章讲得清不清楚 → 走第二轴。
- 上游 `pm-go-to-market` 的原文模板（发布计划、90 天路线图）不在本层。本层只认能被段证据填充的**单元**。

## Quick Reference

| 产物 | 路径 | 规则 |
|---|---|---|
| G 单元集（唯一真相） | `gtm/gtm.yaml` | 只由人改，带 `version` / `status` |
| 单元身份证与五类变更 | `references/gtm-unit-signature.md` | 判据正文，含 `import` 的额外约束 |
| 上游来源台账 | `references/source-ledger.md` | 上游版本、许可证、6→6 映射、**丢弃了什么** |
| 投影台账 | `memory/projection.jsonl` | 只追加，一行一段一单元 |
| 变更提案 | `proposals/GP-NNN-YYYY-MM-DD.md`（如 `GP-001-2026-11-14.md`） | `project.py` 生成，不自动采纳 |
| 版本记账 | `memory/evolution-log.md` | 每次 bump 必写 |
| 交付物 | `deliverables/<scope>/<scope>_gtm.md` | 必须写明针对哪一版 G 单元集 |

## 链 1：6 个上游 framework → 6 个 G 单元

| 上游 (pm-go-to-market v2.3.0, MIT) | 蒸馏为 | facet 数 |
|---|---|---|
| `ideal-customer-profile` | G01 客户剖面 | 4 |
| `beachhead-segment` | G02 滩头市场 | 4 |
| `gtm-motions` | G03 渠道动作 | 7 |
| `growth-loops` | G04 增长回路 | 5 |
| `competitive-battlecard` | G05 对位材料 | 6 |
| `gtm-strategy`（只取 Step 3–4） | G06 消息与度量 | 2 |

上游散文、工具清单、`Further Reading`、发布计划模板**均未复制**。丢弃项逐条记在 `references/source-ledger.md` 第三节——写不出丢弃项就等于抄，这是 `import` 的否决条件。

## 链 2：段台账 → 投影

输入是 `../detail-research/memory/segments.jsonl`（87 段）与其 `mapping.jsonl`。投影规则：

1. **一个段最多一条主投影。** 一个段同时像两个单元时，选信息量大的那个，另一个写进 `note`。允许一个段挂两个单元会让覆盖率各自虚高。
2. **`facet` 必须填。** 单元级覆盖率毫无诊断力，「滩头 12 段」看不出 referral 零覆盖；facet 级才看得出。
3. **`strength`**：`strong` = 原文直接陈述该要素；`weak` = 需要一步推理或只是旁证。只有 `strong` 计入覆盖率分子（`policy.min_projection_strength`）。
4. **`stance: promotional` 的段禁止投影**，这是硬错误不是警告。理由见 `references/gtm-unit-signature.md` 第六节。
5. **未投影的段不报错**，但按 move 分组统计。要能一眼看出「43 段未投影里 14 条是 M05 条款」，而不是数 43 个 id。

## 进化（五类变更）

```bash
python scripts/project.py --lint        # 跨层完整性 + 投影契约 + import 审计
python scripts/project.py --dry-run     # 覆盖率快照 + 提案预览
python scripts/project.py               # 落盘到 proposals/
python scripts/project.py --self-test   # 15 项门禁自检
```

1. 新增 ≥10 条投影，或出现任何归不进现有单元的段，或上游框架升级，就跑一次。
2. 读提案，逐条判：采纳 / 驳回 / 先调阈值。
3. 采纳后**手动**改 `gtm/gtm.yaml`（bump `version`、改 `status`），在 `memory/evolution-log.md` 记：改了什么、依据哪份提案、涉及哪些段。
4. 重跑投影（追加新行，旧行保留），受影响交付物标为过期。

`import` 与另外四类的区别：它改的是**单元集的来源**，不只是内容。所以必须同时更新 `references/source-ledger.md`，否则 `--lint` 的 import 审计会失败。

## 本层的三个已知空洞（首批语料实测，不是缺陷是结论）

| 空洞 | 证据 |
|---|---|
| `G02` referral potential **零覆盖** | 12 段滩头证据里，0 段谈同业社区或口碑扩散 |
| `G04` 增长回路 **5 型全零** | 87 段里没有一条描述回路系数、循环周期或增益。唯一候选 `B-001` 只能算 weak |
| `G05` objection / landmine **零覆盖** | 18 段对位材料全是「对手是谁、强在哪」，没一条写「客户说对手更便宜时怎么答」 |

这三条是「只有 1 个独立来源」下的语料缺口，不是单元集错了。要证伪它们，需要第二批不同机构的语料。

## 铁律

1. `gtm/gtm.yaml` 只由人（或 L3 授权）改。`project.py` 只读。
2. `memory/projection.jsonl` 只追加。
3. `stance: promotional` 的段禁止投影。
4. G 单元不许并进 `units.yaml`；第三轴永不触发第一轴变化。
5. `import` 必须写上游版本、许可证、路径，**以及丢弃了什么**。
6. `output_object` 必须是决策，不是文档。「一份滩头分析报告」不是对象。
7. 阈值按独立 `group` 计。独立来源 < 3 时五类提案一条都不产生。
8. 第三轴的输入永远是 `detail-research` 的段台账。**不许跳过拆段直接投影原文**——那等于在投影阶段贴标签，第三轴永远无法进化。

## Common Mistakes

- 把 ICP 的四个维度拆成四个单元。四者输出同为「客户画像」，拆开后四列覆盖率各自虚高。
- 只填 `g_unit` 不填 `facet`。单元级覆盖率看不出任何空洞。
- 拿 `weak` 当 `strong` 用。一条要三步推理的旁证撑不起一个 facet。
- 把 `B-005`「收益高 3%」当成 `G06 metric`。它是平台自述、无回源，被闸门拦下了——这不是遗漏，是设计。
- 把上游 `gtm-motions` 的工具清单（ZoomInfo、Clay、6sense）抄进 yaml。那是 2026 年的 SaaS 栈，写进来就每年过期一次。
- 上游一升级整份 vendor 重来。只需比对型数与维数，散文不跟踪。

## Red Flags

- `projection.jsonl` 里出现 `stance: promotional` 的 seg_id。
- 某单元的 `facet` 字段全空或大量为空。
- `gtm.yaml` 改了但 `memory/evolution-log.md` 没记录。
- `source-ledger.md` 没写上游版本，或写不出丢弃项。
- 交付物里的段数合计 ≠ `projection.jsonl` 行数。
- 出现「G07」却没有对应的上游 framework 来源。
