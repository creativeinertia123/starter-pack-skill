# 上游来源台账

第三轴的单元不是我想出来的，是从 `pm-go-to-market` 蒸馏来的。本文件记清楚引进关系，以便：

- 上游升级时知道该重读哪个文件
- 分清「上游的主张」与「我在蒸馏时改掉的东西」
- 满足 MIT 许可证的署名要求

## 一、上游

| 项 | 值 |
|---|---|
| 名称 | `pm-go-to-market`（`phuryn/pm-skills` 九个插件之一） |
| 版本 | `2.3.0`（见其 `.claude-plugin/plugin.json` 与 `CHANGELOG.md` 顶部） |
| 作者 | Paweł Huryn，pawel@productcompass.pm，https://www.productcompass.pm |
| 许可证 | MIT |
| 本地路径 | `C:/work/pm-skills-src/pm-go-to-market` |
| 引进日期 | 2026-11-14 |
| 引进方式 | **蒸馏（distill）**：只取框架的单元构成与判据，不复制其 `SKILL.md` 文本 |

未复制任何上游文件。上游的 `skills/*/SKILL.md`、`commands/*.md`、`README.md`、`Further Reading` 链接均未进入本目录。

为什么蒸馏而不 vendor：上游的 `CLAUDE.md` 明确「Skills = nouns/concepts」「No cross-plugin references」——它本身是一套可独立安装的插件。把它整份复制进来，会产生两份会各自漂移的真相；蒸馏成单元后，上游升级只需要比对单元构成，不需要 diff 散文。

## 二、6 → 6 映射

| 上游 skill | 蒸馏为 | 取用的结构 | 处理 |
|---|---|---|---|
| `ideal-customer-profile` | G01 客户剖面 | Demographics / Behaviors / JTBD / Needs 四维 → 四个 facet | 全取 |
| `beachhead-segment` | G02 滩头市场 | 四判据（Burning pain / Willingness to pay / Winnable share / Referral）→ 四个 facet | 全取。上游「60–70% 份额」「10 次访谈」两条数值门槛未进 yaml，理由见第四节 |
| `gtm-motions` | G03 渠道动作 | 7 型（Inbound / Outbound / Paid / Community / Partner / ABM / PLG）→ 七个 facet | 全取，但**去掉了上游每型附带的工具清单**（LinkedIn Sales Navigator、Clay、6sense 等），那些是 2026 年的 SaaS 工具栈，与金融产品研究无关 |
| `growth-loops` | G04 增长回路 | 5 型（Viral / Usage / Collaboration / UGC / Referral）→ 五个 facet | 全取 |
| `competitive-battlecard` | G05 对位材料 | 6 段（Company overview / Quick comparison / Where we win / Where they win / Objections / Landmines）→ 六个 facet | 全取 |
| `gtm-strategy` | G06 消息与度量 | Step 3 消息 + Step 4 成功度量 → 两个 facet | **部分取**，见下 |

## 三、明确丢弃的东西

| 上游内容 | 为什么丢 |
|---|---|
| `gtm-strategy` Step 2「定义营销渠道」 | 与 `gtm-motions` 的 7 型重复。保留两份会让「渠道」这个词同时指向两个单元，判等立刻失效 |
| `gtm-strategy` Step 5「发布计划/时间线」 | 不是单元，是**交付物的章节结构**。单元要能被段证据填充，时间线不能 |
| `gtm-strategy` 的 90-day execution roadmap | 同上 |
| `gtm-motions` 每型的工具清单 | 时效性资产，不是框架。写进单元集会让 yaml 每年过期一次 |
| 上游全部 `Further Reading` | 不搬第三方链接 |
| 上游 `beachhead-segment` 的「60–70% 份额」「至少 10 次访谈」 | 这两个数是原文给的经验值，不是可验证阈值。本 skill 的阈值必须能被现有台账计算，见下 |

## 四、蒸馏时改动了什么（必须留痕）

1. **阈值改成本地可算的**。上游用「60–70% 份额」「10 次访谈」这类外部经验值；本 yaml 只用能对着 `projection.jsonl` 算出来的阈值（覆盖率、签名重叠、段集合重叠）。理由：一条无法被现有台账计算的阈值，等于一条永远不会触发的规则。
2. **`competitive-battlecard` 从「产出物模板」改成「单元」**。上游把它写成一份 markdown 模板（哪些小节、表格几列）。在本体系里模板不是单元——单元必须有 `input_object` 与 `output_object`。所以拆成 6 个 facet，每个 facet 是一个可以单独被证据填空的槽位。
3. **`ideal-customer-profile` 的四维改成 facet 而非四个独立单元**。四维共享同一个 `output_object`（客户画像），按 `references/gtm-unit-signature.md` 第二节判据「output 同、input 异 → 同一单元的两个入口」，它们必须留在一个单元里，不许拆成 G01a–G01d。这是与上游最实质的一处分歧。

## 五、上游升级时怎么处理

1. 比对上游 `skills/*/SKILL.md` 的「框架构成」章节（有几种型、几个维、几条判据），不看散文。
2. 若型数变了 → 走 `import` 变更：在 `gtm/gtm.yaml` 加 facet 或加单元，bump `version`，记 `memory/evolution-log.md`，写清上游新版本号。
3. 若只是措辞或工具清单变了 → 不动。本目录不跟踪散文。
4. 若上游改了许可证或作者 → 改本文件第一节。

MIT 署名要求保留版权声明。本目录不含上游源码，只含对其框架构成的描述性蒸馏，署名见第一节。
