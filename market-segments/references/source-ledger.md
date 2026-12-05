# 上游来源台账 · market-segments

## 一、上游

| 项 | 值 |
|---|---|
| 名称 | `pm-market-research` → `skills/market-segments` |
| 版本 | `2.3.0` |
| 作者 | Paweł Huryn，https://www.productcompass.pm |
| 许可证 | MIT |
| 本地路径 | `C:/work/pm-skills-src/pm-market-research` |
| 引进日期 | 2026-11-14 |
| 引进方式 | **distill** |

未复制任何上游文件。

## 二、蒸馏关系

上游是「5 步流程 + 每段 7 个输出块」的清单。7 块按对象重组为三个单元：

| 上游块 | 蒸馏为 |
|---|---|
| Step 2 Segmentation Criteria | S1 分段维度（5 个 facet：行为/人口/企业/需求/最终选定） |
| Step 3 Segment Definition | S2 分段清单（段数/互斥边界/每块体量） |
| Segment Name & Overview（含 size、growth） | S2 的 `size` facet |
| Key Demographics & Firmographics | S3 分段画像 |
| Jobs-to-be-Done + Key Pain Points + Desired Gains | S4 分段任务与痛点 |
| Product Fit Analysis + Competitive Landscape | S5 分段产品契合（`fit` / `barrier` / `substitute`） |
| Step 5 Opportunity Assessment（growth、competitive intensity） | 未建单元，理由见下 |

## 三、明确丢弃的东西

| 上游内容 | 为什么丢 |
|---|---|
| Step 5「Opportunity Assessment」的增长率与竞争强度 | 与 `market-sizing` 的 Z4、`competitor-analysis` 的 K1 重复。同一份判据不许同时属于两个轴，否则三轴之间无法归因 |
| 「Segment Name」的命名建议 | 排版要求，不是对象 |
| 「Best Practices」5 条 | 提示语。其中「segments 必须 measurable/accessible/distinct」升格为 S2 的 `boundary` facet 定义 |
| `Further Reading` 链接 | 不搬第三方链接 |

## 四、与 `gtm-layer` 的边界（最容易混的一处）

| | `market-segments`（本轴） | `gtm-layer` G01 客户剖面 |
|---|---|---|
| 输出 | 3–5 个互斥分段及其边界 | 一个最该买的人的画像 |
| 输入 | 全量可服务客群 | 客户研究或行为数据 |
| 回答 | 「市场应该切成几块」 | 「其中哪一块里最该先抓谁」 |
| 顺序 | 前者是后者的上游 | 分段之后才谈 ICP |

两者不可合并：分段讲**互斥**，ICP 讲**优先**。合并后「段数」与「一个画像」会挤在同一列覆盖率里。

## 五、上游升级时

只比对每段输出块清单。块变了 → 走 `import`，bump `version`，记 `memory/evolution-log.md`。
