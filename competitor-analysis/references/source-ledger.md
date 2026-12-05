# 上游来源台账 · competitor-analysis

## 一、上游

| 项 | 值 |
|---|---|
| 名称 | `pm-market-research` → `skills/competitor-analysis` |
| 版本 | `2.3.0` |
| 作者 | Paweł Huryn，https://www.productcompass.pm |
| 许可证 | MIT |
| 本地路径 | `C:/work/pm-skills-src/pm-market-research` |
| 引进日期 | 2026-11-14 |
| 引进方式 | **distill**（未复制上游文件） |

## 二、蒸馏关系

上游输出结构是「3 个横截面块 + 每家 5 个块 + 1 个定位建议」。按**对象**重组为 5 个单元：

| 上游块 | 蒸馏为 |
|---|---|
| Market Overview & Definition | K1 市场界定（scope / success_factor / intensity） |
| Competitive Set Summary | K2 竞品名册（roster / position / share） |
| 每家 · Core Product Strengths | K3 `strength` |
| 每家 · Product Weaknesses & Gaps | K3 `weakness` |
| 「validate insights across multiple sources」（Best Practices） | K3 `evidence`（升格为必填槽位） |
| 每家 · Business Model & Pricing | K4 竞品商业模式（pricing / channel / stage） |
| 每家 · Competitive Threats & Advantages | 拆入 K3（能力面）与 K4（阶段面），不单独建单元 |
| Differentiation Opportunities + Positioning Recommendation | K5 差异化机会（unmet_need / white_space / avoid） |

## 三、明确丢弃的东西

| 上游内容 | 为什么丢 |
|---|---|
| 「web search 找 5 家直接对手」这类执行指示 | 工具指示，不是单元。本体系里"找谁"由 K2 的 `roster` facet 承接，不规定用哪个工具 |
| 「12–18 个月竞争风险」 | 是时间视野，不是对象。风险内容落入 K5 的 `avoid` |
| 「Estimated market share」的估算方法 | 与 `market-sizing` 的 Z2 重复。本轴只承接份额**数值**，不承接算法 |
| `Further Reading` 链接 | 不搬第三方链接 |

## 四、蒸馏时改动的地方（留痕）

1. **把「Evidence」从 Best Practices 升为 K3 的必填 facet。** 上游只在提示里说「多源验证」，本轴把它变成可计数的槽位——这样「强弱全靠定性描述」这件事才会在覆盖率上暴露出来。实测结果：K3 的 6 条投影里只有 1 条落在 `evidence`。
2. **把上游的「每家 5 块」重组为 K3/K4 两个单元**，不再按「每家一单元」。原因：如果一个对手一个单元，单元数会随对手数膨胀，而 `output_object`（强弱 / 模式）在对手之间是同一个，按四字段判据必须归并。
3. **K5 独立成单元**，虽然上游把它放在最后一个块。理由：它的 `output_object` 是「可占空白与回避结论」，与逐家画像不是同一类对象，且它是本轴唯一的行动出口。

## 五、与 `gtm-layer` G05 的分工（不可合并）

见 `SKILL.md` 的边界表。一句话：本轴给产品看「该占哪块空白」，G05 给销售看「客户说他们更便宜怎么答」。
上游 `competitive-battlecard`（在 `pm-go-to-market`）与本上游是同一个人写的两套东西，本来就分工不同——蒸馏后保持了这个分工，没有因为"都是竞品"就合并。

## 六、上游升级时

只比对输出块清单与「每家几块」。块变了 → 走 `import`，bump `version`，记 `memory/evolution-log.md`。
