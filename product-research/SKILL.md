---
name: product-research
description: Use when benchmarking competitor products against a minimal-unit product framework, or when the unit set itself needs to evolve. Mode A captures live-product evidence and writes a Chinese prong; Mode B distills observations into merge/split/add/demote proposals. All writes stay inside this skill directory.
---

# Product-Research Prong Mapping

## Overview

Two modes over one loop:

- **Mode A — 采集与映射**: given a product list, capture per-page evidence, record signature observations, map them onto the current unit set, write a Chinese prong.
- **Mode B — 单元蒸馏**: given accumulated observations, compute whether the unit set still holds, emit merge/split/add/demote proposals.

The unit set is a **variable**, not a given. Products are the fixed input. The product × unit matrix is an intermediate artifact, not the deliverable.

## 写入边界（硬约束）

All writes stay inside this skill directory:

```
~/.agents/skills/product-research/
```

Any external project directory (e.g. `C:\work\gt\...`) is **read-only**: read the framework README, the triage list, and existing screenshots by path — never create, edit, rename, move, or delete anything there. If a deliverable seems to belong in the project tree, write it here and hand over the path.

## When to Use

- You have a product list and need to compare them on minimal business units.
- You need the unit set to change on evidence rather than on taste.
- The output must be Chinese markdown plus screenshot evidence.

When NOT to use:

- You only need a quick comparison table without screenshots or web inspection.
- No live site, manual, or screenshot is available as evidence.

## 姊妹 skill：只有文字时走 `detail-research`，要市场侧结论时走 `gtm-layer`

本 skill 的 Mode A 假设你能打开产品。当输入只有文章、研报、白皮书时，先走
`../detail-research/SKILL.md`：它把源文切成 claim 级段，映射到与本文同构的第二轴，
只有通过其第六节闸门的段，才允许追加进 `memory/observations.jsonl`。

要回答「卖给谁、先打哪块市场、靠哪条渠道、有没有增长回路」时，走 `../gtm-layer/SKILL.md`：
它把同一份段台账投影到第三轴（G01–G06，蒸馏自 `pm-go-to-market`）。

三层分工一句话：

| 层 | 轴 | 量什么 | 计量单位 | 冻结/进化 |
|---|---|---|---|---|
| 本 skill | U | 产品**内部**业务对象流转 | 单元 | 冻结 |
| `detail-research` | M | 源文作者的**论证动作** | 段 | 进化 |
| `gtm-layer` | G | 产品**外部**的市场进入要素 | 段 | 进化 |

`detail-research` 产**假设**，`gtm-layer` 产**市场侧假设**，本 skill 产**覆盖**。
文字和投影都拿不到 `independent_entry`，所以它们都不参与任何 `demote` 判定。
三轴同构于同一份四字段身份证 `question / input_object / output_object / downstream`。

## Quick Reference

| Artifact | Path | Rule |
|---|---|---|
| 单元集（唯一真相） | `units/units.yaml` | 只由人改，`status` 反映是否跨产品验证过 |
| 单元身份证与阈值 | `references/unit-signature.md` | 判据正文 |
| 观测台账 | `memory/observations.jsonl` | 只追加，不删不改 |
| 变更提案 | `units/proposals/P-NNN-YYYY-MM-DD.md` | `evolve.py` 生成，不自动采纳 |
| 版本记账 | `memory/evolution-log.md` | 每次 bump 必写 |
| 截图 | `captures/{产品名}_{页面或动作名}.png` | **不带单元名** |
| prong 交付物 | `deliverables/<scope>/<scope>_prong.md` | 必须写明针对哪一版单元集 |
| 文字语料的段台账 | `../detail-research/memory/segments.jsonl` | 姊妹 skill，只追加；进本框架前须过其闸门 |
| 市场进入单元集 | `../gtm-layer/gtm/gtm.yaml` | 姊妹 skill，第三轴；**不许并进本文件的 units.yaml** |

## 单元身份证

A unit is defined by four fields, not by a name: `question`, `input_object`, `output_object`, `downstream`. Full definition, the four change operations, and every threshold live in `references/unit-signature.md`. Thresholds are tunable in `units/units.yaml → policy` without touching code.

## Mode A：采集与映射

1. **读输入（只读外部目录）**
   - 产品清单与分诊列表。
   - 参照框架 README，确认它只是参照；当前单元集以 `units/units.yaml` 为准。

2. **采集（第一段：不贴标签）**
   - Use `kimi-webbridge` against the real browser session, or read an existing manual/PDF.
   - Save to `captures/{产品名}_{页面或动作名}.png` — describe what the page is, never which unit it belongs to.

3. **观测（第二段：抽签名，仍不贴标签）**
   - Append one JSON line per page or action to `memory/observations.jsonl`:
     `{"product","group","date","action","input_object","output_object","page_or_screen","independent_entry","evidence","note"}`
   - `group` carries the independent-product dedup (same group / same white-label engine → same group).
   - `independent_entry` records whether the product exposes this as its own navigation entry — this is the evidence that blocks a false `demote`.
   - A page that matches no existing unit is still recorded. Silent dropping is forbidden.

4. **映射（才轮到单元归属）**
   - Match each observation against `units/units.yaml`. State the version used.
   - Unmatchable observations go to the candidate pool; they are input to Mode B, not a reason to force a fit.

5. **写 prong**
   - `deliverables/<scope>/<scope>_prong.md`, in Chinese, headed by the unit-set version it was mapped against.
   - Structure: summary table → per-unit evidence with screenshots → capability gaps → screenshot index → one-sentence validation.
   - 区分「这家做得好」与「这家覆盖了这个单元」.

## Mode B：单元蒸馏（进化）

```bash
python scripts/evolve.py --dry-run    # 看提案，不落盘
python scripts/evolve.py              # 落盘到 units/proposals/
python scripts/evolve.py --self-test  # 自检聚类逻辑
```

1. 观测新增 ≥ 5 条，或出现任何无法归入现有单元的观测，就跑一次。
2. 读提案，逐条判：采纳 / 驳回 / 先调阈值。
3. 采纳后手动改 `units/units.yaml`（bump `version`，改 `status`），并在 `memory/evolution-log.md` 记：改了什么、依据哪份提案、涉及哪些观测。
4. 受影响 scope 的 prong 标记为过期，重映射。

## 铁律

1. `evolve.py` 永不写入 `units/units.yaml`。版本 bump 是人的动作。
2. `memory/observations.jsonl` 只追加。观测错了就追加更正行，保留原始记录。
3. 归不进任何单元的产品或页面进候选池，不许静默丢弃。
4. 采集阶段不贴单元标签。贴了，单元集就永远不可能进化。
5. 单元集有版本号，每份 prong 必须写明它针对哪一版。
6. 外部项目目录只读。
7. 文字语料不得提供 `independent_entry`。`detail-research` 的段产出只能进观测台账、不能参与 `demote` 判定。

## Common Mistakes

- 在采集阶段就用现有单元名命名截图，把先验标签固化进证据。
- 只做 `add`，不做 merge/split/demote——框架会退化成功能清单。
- 按产品数而非独立产品数（`group`）计阈值，被同集团白标品牌刷满。
- 样本不足就下 demote 判断，把"没数据"当成"没覆盖"。
- 提案未经人审就当成结论写进 prong。
- Mapping a product to a unit without a screenshot to support it.
- Writing the prong in English when the deliverable must be Chinese.

## Red Flags

- A product appears in a table but has no evidence file.
- A prong does not state which unit-set version it used.
- `units/units.yaml` was modified and `memory/evolution-log.md` has no matching entry.
- 观测里出现 `unit` 字段——说明有人在采集阶段就贴了标签。
- 任何写入落到本 skill 目录之外。
