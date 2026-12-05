# GTM 单元集进化日志

每次 `gtm/gtm.yaml` 版本 bump 记一条：改了什么、依据哪份提案、涉及哪些段。
只追加。

## v0.1.0 · 2026-11-14 · import（外部框架引入）

- 变更：新建第三轴，6 个 G 单元 / 25 个 facet。
- 上游：`pm-go-to-market` v2.3.0，Paweł Huryn（Product Compass），MIT。
  本地路径 `C:/work/pm-skills-src/pm-go-to-market`。
- 引进方式：**distill**。未复制任何上游文件。6 上游 framework → 6 G 单元一一对应。
- 丢弃项（详见 `references/source-ledger.md` 第三节）：
  - `gtm-strategy` Step 2（channels）→ 并入 G03，避免「渠道」一词指向两个单元
  - `gtm-strategy` Step 5（launch plan）与 90 天路线图 → 不是单元，是交付物结构
  - `gtm-motions` 每型的工具清单（ZoomInfo / Clay / 6sense 等）→ 时效性资产
  - 上游全部 `Further Reading` 链接
  - `beachhead-segment` 的「60–70% 份额」「10 次访谈」→ 无法被本地台账计算的阈值，不引入
- 改动上游的三处（留痕）：
  1. 阈值全部换成本地可算的覆盖率/重叠度，不用上游经验值。
  2. `competitive-battlecard` 从「markdown 模板」改写为「单元 + 6 facet」。
  3. `ideal-customer-profile` 四维保留为同一单元下的 facet，不拆成四个单元（四者 output 同为客户画像）。
- 依据：无提案。本次是初始化，不是进化。
- 性质：**import 即 unvalidated**。独立来源数 = 1（三篇 Halo 拆解同 group）。
- 门禁结果：`project.py` 判定「独立来源数 1 < 3，五类提案一条都不产生」，提案 0 条。设计预期。
- 投影：87 段中 44 条进入投影，43 段未投影（按 move 分组可审计：M05 条款 14、M04 机制 9、M02 量化 5…）。
- 闸门拦下 2 条候选：`B-005`（自称收益高 3%，本可当 G06 metric）、`B-022`（自称即时流动性首例，本可当 G06 message）。两者 `stance: promotional`，硬拦。
- import 审计：`seed` 五要素齐备、上游路径在盘、6 个 `source_framework` 均在上游存在、无单元冒充 `validated`。

## 首批语料暴露的三个空洞（Observation，不构成提案）

样本不足不下判定，故不作任何 split / demote。仅登记，供第二批语料对照。

1. `G02` 的 `referral` facet 零覆盖：12 段滩头证据全是体量/增速/准入，无一段谈同业口碑扩散。
2. `G04` 增长回路 5 型全零（strong 口径）：唯一候选 `B-001`（发行商越多→条款越好→投资者越多）只算 weak，原文未给回路系数、循环周期或增益。
3. `G05` 的 `objection` 与 `landmine` 零覆盖：18 段对位材料全是「对手是谁、强在哪」，无一条写「客户说对手更便宜时怎么答」。

这三条同时是语料缺口与层级缺口——第一轴 `U1–U4` 完全没有增长侧单元，本层是补位，不是重复。

## 待办

- 累计 ≥3 个独立 group（不同机构、不同产品）后再跑 `project.py`，届时 merge / split / demote 才有意义。
- 上游升级时：只比对型数与维数，不改散文。流程见 `references/source-ledger.md` 第五节。
