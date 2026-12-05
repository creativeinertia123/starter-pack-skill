# structured-product-describer

场外结构化产品（OTC structured products）的拆解技能：全量知识库 + 三维拆解 + 客户需求反推。

## 它解决什么

遇到 FCN、凤凰、DCN、安全气囊、二元、一触即付、领式、累购这类条款问题时，先用本地权威数据查，再按族套三维度拆，最后把新知识沉淀回台账——不靠模型记忆编条款。

## 结构

```
SKILL.md                 技能入口：定位、四钱源框架、模式 0/A/B/C、输出规范
references/
  products.json          16 个产品 x 39 个属性，权威数据源
  dimensions.md          四族三维度判定流程
  writing-rules.md       面向客户的写作规范与金融护栏
memory/
  structure-ledger.md    拆解落账台账（只追加）
  evolution-log.md       规则进化记录
  client-vocabulary.md   客户口径词表
scripts/
  lookup.py              查产品 / 查单项 / 横向对比 / 按市场
  decompose.py           拆解结果落账
  intake.py              客户原话 -> 需求假设卡 + 问题清单
  distill.py             台账蒸馏，把新规则合并回 references
```

## 用法

技能由 agent 自动触发，也可以直接跑脚本：

```bash
python scripts/lookup.py --product FCN
python scripts/lookup.py --product 凤凰 --term 敲入观察日
python scripts/lookup.py --term 派息票息
python scripts/lookup.py --market 震荡市
python scripts/intake.py "客户想要一个震荡市里能收票息、跌 20% 能接货的结构"
python scripts/decompose.py
python scripts/distill.py
```

## 安装

放进 agent 的 skills 目录即可：

```bash
git clone <this-repo> ~/.agents/skills/structured-product-describer
```

## 铁律

- `references/` 只被蒸馏更新，不手改。
- `memory/` 只追加不删除，【待归档】进开放问题区。
- 不编造数字与条款；缺数据写"未披露/待确认"，推断以"判断："开头。
