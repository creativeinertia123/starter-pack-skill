---
name: evolution-log
type: topic
description: 蒸馏日志。每次模式C蒸馏记录一条：合并了什么、回写了 references 哪里、为什么。
sources: [conversation 2026-11-07, 场外结构化产品对比参考.md, skill internal]
aliases: [蒸馏日志, evolution log]
created: "2026-11-07"
last_updated: "2026-11-07"
---

## 蒸馏记录

### 2026-11-07 v2 初始化
- 数据源: 场外百科全书雪球对比页 13产品x34属性，编码进 references/products.json
- 回写: 建立四族(A派息票据/B保本参与/C定价积木/D组合对冲)三维度框架；13产品全部预拆解进 dimensions.md
- 规则: 待归档未解要素一律进 dimensions.md 开放问题区，不许静默丢弃
- distill.py 改为机械触发：新增满5条或有待归档即记日志并打蒸馏标记
### 2026-11-07 数据补录与族名调整
- 数据源: 场外百科全书雪球对比页 ids=1,102,103,104,105,126,127,118,120,108,111,301,302，webbridge 抓取
- 回写:
  - products.json: 16产品x39属性；新增 经典雪球(族A锚)、单鲨看涨、单鲨看跌(族C)
  - 族C 由 "定价积木" 更名为 "离散期权"，anchor 更新为离散收益/触发条件的期权单腿结构说明
  - dimensions.md 同步增加 经典雪球、单鲨看涨、单鲨看跌 拆解行
  - SKILL.md / scripts / memory 文案同步刷新
### 2026-11-07 蒸馏触发
- 触发条件: 新增 5 条
- agent 动作: 把新结构的共性规则合并进 references/dimensions.md 横向规律区或对应族表；
  待归档条目的未解要素写入开放问题区；合并后在本文件记录合并摘要。
