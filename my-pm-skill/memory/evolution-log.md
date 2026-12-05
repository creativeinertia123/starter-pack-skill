# 家族级变更日志

只记**跨 skill 的结构变更**：新增/删除一级 skill、迁移目录、改共用引擎、改轴间接线。
各轴自己的单元集变更记在各自 `memory/evolution-log.md`，不在这里重复。

只追加。

## 2026-11-14 · 注册结构修正：从嵌套改为扁平

- 现象：`my-pm-skill/` 目录一旦拥有根 `SKILL.md`，加载器不再向下递归，六个子 skill 从 skill 目录中**整体消失**，只剩 `my-pm-skill` 一个。
- 根因：skill 发现规则是「目录内有 SKILL.md → 该目录是一个 skill，停止下降」。原来能找到 `detail-research` 等，恰恰是因为 `my-pm-skill/` 当时没有根 SKILL.md——这是巧合，不是设计。
- 结论：**母 skill 不能同时是子 skill 的容器**。两个要求在原结构里互斥。
- 变更：把六个子 skill 上移到 skill 根，与母 skill 并列。
  - `my-pm-skill/{product-research,detail-research,gtm-layer}/` → `{product-research,detail-research,gtm-layer}/`
  - 共用引擎留在 `my-pm-skill/scripts/axis_engine.py`
  - 所有 `../<sibling>/...` 相对引用两边一起搬，路径不变，故未产生一处断链
- 术语连带修正：「父 skill / 父框架」→「第一轴 / 第一轴 skill」，因为 `product-research` 现在是兄弟不是父级。改了 5 个 operative 文件（`detail-research/SKILL.md`、`references/move-signature.md`、`references/segment-schema.md`、`sources/index.md`、`gtm-layer/memory/evolution-log.md`）。
- 未改：`detail-research/deliverables/halo-2018/halo-2018_segments.md` 与 `gtm-layer/deliverables/halo-2018/halo-2018_gtm.md` 里的「父框架」字样。它们是已交付记录的原文，保留历史措辞，不追改。
- 注册核对：7 个一级 skill 的 `frontmatter name` 与目录名**逐个比对 7/7 一致**；两个 skill 根下共 15 个 SKILL.md，**无重名**。

## 2026-11-14 · 新增三个一级 skill

- `market-sizing`（Z 轴）、`market-segments`（S 轴）、`competitor-analysis`（K 轴），均蒸馏自 `pm-market-research` v2.3.0（MIT）。
- 上游是「输出块清单」而非类型集，故**按块拆单元**，与 `gtm-layer` 的按型拆不同。丢弃项与改动留痕见各 skill 的 `references/source-ledger.md`。
- 三轴共用一个新引擎 `my-pm-skill/scripts/axis_engine.py`（17 项自检），没有各抄一份 `project.py`。

## 已知待办

- `gtm-layer/scripts/project.py` 与 `my-pm-skill/scripts/axis_engine.py` 功能重叠。引擎已支持 `record:` 字段映射可接管 G 轴，尚未迁移——为的是不在一轮里同时动已上线且已验证的代码。
- 全家族仍停在 `unvalidated`：独立来源只有 `halo-2018` 一个 group。要解冻须引入第二、第三个不同机构的语料。
