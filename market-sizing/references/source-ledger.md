# 上游来源台账 · market-sizing

## 一、上游

| 项 | 值 |
|---|---|
| 名称 | `pm-market-research` → `skills/market-sizing` |
| 版本 | `2.3.0` |
| 作者 | Paweł Huryn，https://www.productcompass.pm |
| 许可证 | MIT |
| 本地路径 | `C:/work/pm-skills-src/pm-market-research` |
| 引进日期 | 2026-11-14 |
| 引进方式 | **distill**：只取产出块与方法要求，不复制其 `SKILL.md` 文本 |

未复制任何上游文件。

## 二、蒸馏关系

上游是**分析流程 + 输出结构**（7 步 + 7 个输出块），不是可枚举的类型集。所以蒸馏方式与 `gtm-layer` 不同：

- `gtm-layer` 的上游有「5 种回路、7 种动作、4 条判据」这类可数型集 → 按型拆 unit。
- 本上游给的是「必须产出哪些块」→ **按块拆 unit**。

| 上游步骤 | 蒸馏为 |
|---|---|
| Step 1 Market Definition | Z1 市场界定 |
| Step 2 Top-Down + Step 3 Bottom-Up | Z3 双算对账（两条算法合并为一个单元，因为它们是同一件事的两条路径） |
| Step 4 SAM Scoping + Step 5 SOM | Z2 体量三档 |
| Step 6 Growth Projection | Z4 增长与驱动 |
| Step 7 Assumption Mapping | Z5 假设与风险 |

## 三、明确丢弃的东西

| 上游内容 | 为什么丢 |
|---|---|
| 「Market Summary Table」（当前/2–3 年投影两列） | 是交付物排版，不是单元。表会被 Z2 + Z4 填满，不需要独立单元 |
| 「Best Practices」10 条 | 是提示语不是判据。其中两条已升格为硬规则：「必须双算交叉验证」→ Z3 的存在理由；「标注估计 vs 数据」→ Z5 的 `assumption` facet |
| 「用 web search 找当前行业数据」 | 工具指示，与单元无关 |
| `Further Reading` 链接 | 不搬第三方链接 |

## 四、蒸馏时改动的地方（留痕）

1. **加了一个上游没有的 facet：`Z2.unit`（计价口径）**。上游只说「distinguish value-based vs volume-based」，落在 Best Practices 里；本轴把它升为必须填的槽位，因为 Halo 语料里三个体量数字互不咬合，正是口径混淆所致。
2. **把 top-down / bottom-up 合并进 Z3**，而不是各占一个单元。上游把二者列为 Step 2 与 Step 3，但它们的 `output_object` 相同（同一个市场的体量），按四字段判据「output 同、input 异 → 同一单元的两个入口」，必须合并。
3. **阈值全部本地可算**，不采用上游任何经验值。

## 五、上游升级时

只比对输出块清单（是不是多了块、少了块），不看散文。块变了 → 走 `import` 变更，bump `version`，记 `memory/evolution-log.md`。
