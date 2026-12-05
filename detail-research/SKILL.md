---
name: detail-research
description: Use when a product research decision has to come out of long-form prose — 公众号拆解、研报、白皮书、产品手册 — rather than a live product. Cuts the source into claim-level SEGMENTS under a frozen record contract, then maps each segment onto two orthogonal axes (which业务对象 flows / which论证动作 the author is performing) and grows the move axis from evidence only. 触发词：把这几篇文章拆成段、做语料诊断、这份研报靠不靠得住、把文章变成单元证据。
---

# Detail Research —— 语料侧的段级拆解与第二轴进化

## Overview

第一轴 skill 的 Mode A 拿浏览器去采产品。本 skill 处理另一种输入：**只有文字**。
一篇万字拆解里到底有多少可用的产品证据，不能靠读后感回答，必须有计量单位。

本 skill 的计量单位是**段**，比第一轴的单元更小，且与单元正交：

| 轴 | 冻结/进化 | 计量单位 | 回答 |
|---|---|---|---|
| 第一轴 `product-research` | **冻结** | 单元 `U*`（`../product-research/units/units.yaml`） | 产品覆盖了哪个业务对象 |
| 第二轴（本 skill） | **进化** | move `M*`（`moves/moves.yaml`） | 这段文字在替读者做什么论证 |

「框架保持一致」= 两轴的身份证字段完全相同：`question / input_object / output_object / downstream`。
「else self evolving」= 第二轴的 move 集像单元集一样带版本、走 add/merge/split/demote、由人批、只追加台账。

## 写入边界（硬约束）

所有写入都在：

```
~/.agents/skills/detail-research/
```

- **`../product-research/units/units.yaml` 本 skill 永不写入**。第二轴再乱，也不许回声改第一轴。
- 外部项目目录只读。
- 唯一允许对第一轴的写入是 `../product-research/memory/observations.jsonl` 的**追加**，且必须通过下面第六节的闸门。

## When to Use

- 手上只有文章/研报/白皮书，要判断它能支撑到什么程度的产品结论。
- 要把公众号拆解变成可进入第一轴观测台账的证据。
- 第二轴（move 集）该不该增删——需要累计语料。
- 要证明某份语料**漏了什么**，而不是只说它讲了什么。

When NOT to use:

- 能直接打开产品页面时 → 走第一轴 Mode A，本 skill 是它的补充不是替代。
- 只需要一份摘要或读书笔记。
- 源文没有可逐字引用的文本（纯图、视频、付费墙后的残缺页）。

## Quick Reference

| 产物 | 路径 | 规则 |
|---|---|---|
| 原文逐字 | `sources/{key}.md` | 与抓取结果逐字一致，不得编辑 |
| 源文元数据 | `sources/index.md` | 标题、URL、日期、图缺失说明、group 判定 |
| 段记录契约 | `references/segment-schema.md` | **冻结面**。改它=换计量单位，历史全部作废 |
| move 身份证 | `references/move-signature.md` | 第二轴判据，与 `unit-signature.md` 同构 |
| 段台账 | `memory/segments.jsonl` | 只追加。**不含 move / unit 字段** |
| 映射台账 | `memory/mapping.jsonl` | 只追加。含 move、unit、版本、置信度 |
| move 集（唯一真相） | `moves/moves.yaml` | 只由人改，带 `version` 与 `status` |
| 变更提案 | `proposals/PR-NNN-YYYY-MM-DD.md` | `scripts/moves.py` 生成，不自动采纳 |
| 版本记账 | `memory/evolution-log.md` | 每次 bump 必写 |
| 拆解交付物 | `deliverables/<scope>/<scope>_segments.md` | 必须写明针对哪一版 move 集 |

## 两段式：切段不贴标签

这是第二轴能不能进化的**前置条件**，与第一轴第五节同构。

**第一段 · 切段（`segments.jsonl`）**

1. 抓原文 → `sources/`，一字不改。
2. 按 `references/segment-schema.md` 切段。一个段 = 一处不可再分的可证伪断言。
3. 填 `verbatim`（逐字，≤120 字）、`claim`（一句话、可被反例推翻）、`object_flow`、`quant`、`stance`、`group`。
4. **禁止**写 `move`、`unit`、`importance`。违者 `--lint` 直接报错。

**第二段 · 映射（`mapping.jsonl`）**

5. 逐段映射到 `moves/moves.yaml` 的 move，写入 `move_version`。
6. 若该段同时描述了某个业务对象的流转，再映射到第一轴的 `unit`，写入 `unit_version` 与 `confidence`。
7. 归不进任何 move 的段，照样追加进 `segments.jsonl`，**不写映射**——它们进候选池，是 `add` 提案的唯一来源。静默丢弃禁止。

## 第二轴进化（move 集）

```bash
python scripts/moves.py --lint        # 记录契约校验（逐字依据、禁写字段、不可证伪评语）
python scripts/moves.py --dry-run     # 覆盖率快照 + 提案预览，不落盘
python scripts/moves.py               # 落盘到 proposals/
python scripts/moves.py --self-test   # 10 项门禁自检
```

1. 新增 ≥5 条段记录，或出现任何归不进现有 move 的段，就跑一次。
2. 读提案，逐条判：采纳 / 驳回 / 先调阈值。
3. 采纳后**手动**改 `moves/moves.yaml`（bump `version`、改 `status`），并在 `memory/evolution-log.md` 记：改了什么、依据哪份提案、涉及哪些段。
4. 重跑映射（追加新 `mapping.jsonl` 行，旧行保留），受影响 scope 的交付物标为过期。

阈值全部在 `moves/moves.yaml → policy`，改阈值不改代码。

## 闸门：什么能进第一轴的观测台账

只有同时满足下面两条的段，它的 `object_flow` 才允许追加进 `../product-research/memory/observations.jsonl`：

1. 该段的 move 属于**研究通用语法**（覆盖率 > 0.80，或已在 ≥3 个独立 group 中被验证）；
2. `stance` 不为 `promotional`。

理由：否则一篇软文的宣传句就能凭自身改写单元集。这条是两轴之间唯一的硬连接，取消它，第一轴就被第二轴污染。

注意：本 skill 的段**证明不了产品覆盖**。源文没截图、没界面、没成交记录，它证明的是「作者这样描述」，不是「产品这样运作」。第一轴的 `independent_entry` 字段永远只能由实采获得。

## 下游消费者：`gtm-layer` 的第三轴

`../gtm-layer/` 把本文的段台账**只读**投影到第三轴（G01–G06，市场进入要素，蒸馏自 `pm-go-to-market`）。

对本文的三条影响：

1. `memory/segments.jsonl` 与 `memory/mapping.jsonl` 从此有第二个消费者。**改契约前先看 `../gtm-layer/references/gtm-unit-signature.md`**——它引用本文的 `group`、`stance`、`move`、`move_version` 四个字段，删任一个都会让第三轴断裂（`project.py --lint` 会报「跨层引用断裂」）。
2. `stance: promotional` 的段在两个下游都被硬拦。这不是巧合，是同一条闸门的两处实现。
3. 本文新增段后，第三轴**不会自动更新**。要跑 `python ../gtm-layer/scripts/project.py --dry-run` 看新段是否产生新投影；未投影的段会按 move 分组列出，可审计。

## 铁律

1. `moves/moves.yaml` 只由人（或 L3 授权）改。`moves.py` 只读不写它。
2. `segments.jsonl` / `mapping.jsonl` 只追加。改错就追加更正行。
3. 切段阶段不贴 move / unit 标签。贴了，第二轴永远不可能进化。
4. `verbatim` 必须能在 `sources/` 里逐字找到。`--lint` 会逐个校验，改写即报错。
5. 阈值按**独立 group** 计数，不按篇数、不按段数。
6. 独立 group 数 < 3 时，四类提案一条都不产生。读到一篇就想重构分类法，是本 skill 最常犯的错。
7. 第二轴的变化永远不许触发 `../product-research/units/units.yaml` 的变化。
8. 每个 move 的 `output_object` 必须是名词短语。「讲得很清楚」是评语不是对象。

## Common Mistakes

- 用源文自带的章节号当段边界。章节是作者的排版，不是断言边界。
- 一条 200 字的段里塞两个可分别证伪的断言，之后无法映射到两个不同 move。
- `verbatim` 手打改写。校验器能抓，但抓不到「意思对措辞小改」——那属于伪造证据。
- 把 `source`（篇目）当独立来源计数，三篇同系列文章就凑够了 3 个来源。
- 只做 `add`，不做 merge/split/demote。第二轴会退化成标签列表。
- 拿段数当覆盖率的分子。一段条款拆解能产出 15 段，不证明条款最重要。
- 把 `stance: promotional` 的宣传句写进第一轴的观测台账。
- 交付物不写 move 集版本，跨版本比较覆盖率。

## Red Flags

- `segments.jsonl` 里出现 `move` 字段——有人在切段阶段就贴了标签。
- 某 move 的 `verbatim` 在 `sources/` 里查不到。
- `moves/moves.yaml` 改了但 `memory/evolution-log.md` 没记录。
- 独立 group 数 = 1，却出了 merge/split/demote 提案。
- 交付物里的段数合计 ≠ `segments.jsonl` 的行数。
- 任何写入落在本 skill 目录之外（除第六节允许的那一处追加）。
- 第三轴（`../gtm-layer/`）报「跨层引用断裂」——说明有人改了 `group` / `stance` / `move` / `move_version` 而没通知下游。
