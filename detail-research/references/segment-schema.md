# 段记录契约（固定，不随版本进化）

> 本文是 `detail-research` 的**冻结面**。第二轴（move）可以增删改，本文的字段、编码规则、不可写入项一律不许变。
> 变它等于换掉计量单位，所有历史段记录会一起失效。

## 一、为什么要冻结记录契约

`../product-research/references/unit-signature.md` 冻结了「什么是一个单元」。
本文冻结的是「什么是一个段」——比单元更小的计量单位。

段是**语料侧的原子**，单元是**产品侧的原子**。两者的关系是映射，不是包含。
一旦段记录允许自由加字段，映射结果就不再可比：昨天 20 个字段、今天 25 个字段，覆盖率、重叠度、聚类全部失去分母。

## 二、段是什么

一个段 = **原文中一处不可再分的、可证伪的断言或标注**。

判定规则：

- 一句话里出现两个可以分别被证伪的断言 → **必须切两段**
- 一句话是同一个断言的条件、举例或限定 → **不切**，留在同一段
- 纯排版（小标题、分隔符、图片占位、结尾落款）→ `kind: heading` / `figure` / `boilerplate`，**仍然记一段**，因为「源文这里有图但无数」本身就是证据
- 图表出现但正文无数据 → `kind: figure`，`quant: null`，`note` 写明「图不可读」

## 三、字段表

每行一个 JSON 对象，写入 `memory/segments.jsonl`，一行一段。

| 字段 | 必填 | 类型 | 含义 |
|---|---|---|---|
| `seg_id` | ✓ | string | `{源key}-{三位序号}`，如 `A-004`。生成后永不变更、永不复用 |
| `source` | ✓ | string | 篇目键 `A` / `B` / `C`，对应 `sources/index.md`。**这是篇目，不是独立来源** |
| `group` | ✓ | string | 独立来源去重键。同一作者同一系列的多篇共用一个 `group`。所有阈值按 `group` 计数，不按 `source` 计数 |
| `section` | ✓ | string | 源文自带的编号节（`01`..`10`、`总结`）。**用源文的，不自造** |
| `kind` | ✓ | enum | `claim` / `figure` / `heading` / `boilerplate` |
| `verbatim` | ✓ | string | 原文逐字摘录，≤120 字。禁止改写、禁止补字、禁止翻译。用「」替代半角引号以免破坏 JSON |
| `claim` | ✓ | string | 一句话断言，必须可被反例推翻。不许出现「很重要」「值得关注」这类不可证伪的评语 |
| `object_flow` | | object | `{"in": "...", "out": "..."}`，仅当该段描述了某种输入→输出的流转。否则为 `null` |
| `quant` | | array | 该段出现的数字原样（`["3万亿美金"]`）。无数字为 `null` |
| `entities` | | array | 该段点名的玩家/产品/机构 |
| `stance` | ✓ | enum | `factual` / `evaluative` / `normative` / `promotional`。作者是在陈述、评价、建议，还是宣传 |
| `note` | | string | 采集者的怀疑点、缺口、需要二次核实的项 |
| `captured_at` | ✓ | string | `YYYY-MM-DD` |

## 四、禁止写入的字段（铁律）

以下字段**永远不许出现在 `segments.jsonl`**：

- `move` / `move_id`
- `unit` / `unit_id`
- `importance` / `priority` / `score`

原因与第一轴第五节同构：**采集阶段贴标签，第二轴就永远不可能进化**。
一旦在切段时就按现有 move 分类，所有「这段什么move都不是」的观测都不会被写下来，而这类观测正是 `add` 提案的唯一来源。

映射写在独立的 `memory/mapping.jsonl`，一行一映射，同样只追加。

## 五、mapping 记录

| 字段 | 必填 | 含义 |
|---|---|---|
| `seg_id` | ✓ | 被映射的段 |
| `move` | ✓ | 该段的主要论证动作，取自 `moves/moves.yaml` |
| `move_version` | ✓ | 映射当时使用的 move 集版本，如 `v0.1.0` |
| `secondary` | | 次要 move（最多一个）。超过一个说明该段切得不够细 |
| `unit` | | 若该段同时描述了「某个业务对象的流转」，映射到第一轴的单元 id |
| `unit_version` | | `../product-research/units/units.yaml` 的版本 |
| `confidence` | | `high` / `medium` / `low`。`low` 进人工复核清单 |
| `note` | | 映射理由，一句话 |
| `mapped_at` | ✓ | `YYYY-MM-DD` |

一个段可以被重新映射（新版本 move 集），表现为**追加**一条新行，不覆盖旧行。
统计时只取每个 `seg_id` 的最后一条。

## 五之二、为什么 `source` 和 `group` 必须分开

这是本契约里最容易出错的一处，第一轴已经踩过同构的坑（`product` vs `group`）。

- `source` = 篇目。三篇 Halo 拆解 = 3 个 source。
- `group` = 独立来源。三篇 Halo 拆解 = **1 个 group**，因为同一机构、同一系列、同一产品。

按 `source` 计覆盖率，等于奖励把一个判断拆成三篇发。本批 87 段来自 3 篇，按 `source` 数 3、按 `group` 数 1——后者才是事实，也正是本批语料**不足以触发任何变更判定**的依据。

## 六、追加规则

1. `memory/segments.jsonl` 与 `memory/mapping.jsonl` **只追加**。发现切错、映射错，追加更正行，原行保留。
2. `seg_id` 不复用。删掉的段序号永久空缺。
3. 每个 `claim` 的 `kind: claim` 段必须能在 `sources/` 里找到逐字依据。找不到 → 该段无效，必须追加一条 `kind: boilerplate` 的空废止记录说明原因。
4. 同一句原文不许切成两个 `claim` 段重复计入。
