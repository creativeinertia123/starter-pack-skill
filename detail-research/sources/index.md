# 源文清单

原文逐字保存，不得改动。元数据只在这里记，不写进正文文件。

## A

- file: `sources/A_up.md`
- title: Halo——结构化票据数字投资平台（上篇）
- url: https://mp.weixin.qq.com/s/cmLluhSmhHVyj5CSPV1h3Q
- author: 尹文强 / 芮萌 / 吴欣 · 中欧财富管理研究中心
- published: 2018-09-15
- chars: 4063
- sections: 01 02 03
- captured: 2026-11-14 via kimi-webbridge `read_page`
- 载体性质: 二手转述（研究机构公众号拆解），非厂商文档、非实盘截图
- 图: 正文引用「Halo 提供的结构化金融产品品牌」「2016 年结构化产品表现」两张图，**未附可读数据源**

## B

- file: `sources/B_mid.md`
- title: Halo——结构化票据数字投资平台（中篇）
- url: https://mp.weixin.qq.com/s/NtwikzgPZ-mt3JUeXVAbHw
- published: 2018-09-17
- chars: 2590
- sections: 04 05 06 07
- 图: 「结构化票据报价对比表」「Halo 发展时间线」两张图，正文无表内数值

## C

- file: `sources/C_down.md`
- title: Halo——结构化票据数字投资平台（下篇）
- url: https://mp.weixin.qq.com/s/eHGvzu99gYTVDgGwxZ0JPw
- published: 2018-09-18
- chars: 2234
- sections: 08 09 10 + 总结
- 图: 「Halo 与 Deritrade 平台对比」图表，正文无表内数值

## group 判定

三篇为同一作者、同一系列、同一产品 Halo。按`../product-research/references/unit-signature.md` 第三节，**计 1 个独立产品、1 个 group**。因此本批语料**不足以触发任何已证实的单元集变更**——这是 seed，不是验证。

---

## D

- file: `sources/D_srp_2025.md`
- title: FinIQ builds momentum into 2026 with strong tailwinds
- url: https://www.structuredretailproducts.com/insights/82013/finiq-builds-momentum-into-2026-with-strong-tailwinds
- author: SRP（structuredretailproducts.com），对 FinIQ director Nitish Bandle 的专访
- published: 2025-12-08（日期取自 `foreign/finiq_in_news.md` 条目 1；正文页未印日期）
- captured: 2026-11-14 via FetchURL
- 载体性质: 二手（行业媒体专访）。受访者是厂商高管，故厂商口径的表述多为口述自陈
- 抓取形态: **正文主文提取**，导航栏、页脚、推荐位未收录。与浏览器所见 HTML 非逐字等同
- 图: 正文仅有受访者照片，无图表

## E

- file: `sources/E_srp_taiwan.md`
- title: Taiwan Q1 2026: issuance jumps 84% driven by equity baskets, UBS ramps up supply
- url: https://www.structuredretailproducts.com/insights/83274/taiwan-q1-2026-issuance-jumps-84-driven-by-equity-baskets-ubs-ramps-up-supply
- author: SRP 研究报道（数据源 SRP 自有数据库）
- published: 2026-04-23（取自 `finiq_in_news.md`；正文页未印日期）
- captured: 2026-11-14 via FetchURL
- 载体性质: 二手（数据商市场报道）。**本批语料唯一的第三方量化来源**
- 抓取形态: 正文主文提取；正文提到两张 SRP 图表（季度发行量、资产类别），**图未随文保存**
- 注意: 文末有 SRP 免责声明，明确数据由第三方提供

## F

- file: `sources/F_finews_laka.md`
- title: Swiss Boutique Digitizes Structured Products With Singapore Fintech
- url: https://www.finews.asia/finance/44300-swiss-boutique-digitizes-structured-products-with-singapore-fintech
- author: finews.asia
- published: 2025-11-05（取自 `finiq_in_news.md`；正文页未印日期）
- captured: 2026-11-14 via FetchURL
- 载体性质: 二手（财经媒体报道，基于厂商 media release）
- 抓取形态: 正文主文提取
- 注意: 文中「Founded in 2001」出现一次，与本批其他材料对成立年份的表述需并置核对

## 尚未入 sources 的材料（暂记在此）

- `C:\work\gt\OptionAppWork\min_fractionable_unit\finiq\` 20 张 PNG：**一手**厂商产品册，每页一张真实界面截图，含产品线命名与功能文案。文案与界面小字均已逐页转录入库
- `foreign/finiq.md`：二手汇编（CB Insights 档案 + RocketReach），**无单一作者、正文不可回源至原页**。其竞品名册可用，其余数字需回源后再引
- `foreign/finiq_in_news.md`：不是语料，是抓取地图。其中「自家新闻稿/软文」一节属 `promotional`，按闸门不得投影

## group 判定（FinIQ-2003）

- D 作者 SRP（行业媒体），受访者 FinIQ
- E 作者 SRP（数据报道），对象为台湾市场与发行商
- F 作者 finews.asia，对象为 Laka Capital 与 FinIQ
- 三家媒体机构不同、角度不同（厂商专访 / 市场数据 / 客户落地），但 **E 的核心对象是台湾市场而非 FinIQ**，D 与 F 的事实来源都是 FinIQ 自己的口径

按 `../product-research/references/unit-signature.md` 第三节的去重逻辑：

- **D 与 F 计 1 个独立来源**（同一被述对象 FinIQ 的自陈口径，经两家媒体转述）
- **E 计 1 个独立来源**（SRP 自有数据，非厂商提供）
- 20 张产品册为**厂商自出版**，与 D/F 同源，**不另计**

因此本批语料 `group: FinIQ-2003` 下最多 **2 个独立来源**，仍低于各轴 `min_independent_sources: 3`。冻结状态不因本批解除。
## H

- file: `sources/H_wealthmosaic_vendor.md`
- title: FinIQ - The Wealth Mosaic（供应商目录页的 Business introduction 与 Solutions 段）
- url: https://www.thewealthmosaic.com/vendors/finiq/
- author: The Wealth Mosaic（行业供应商目录）收录的 **FinIQ 自述文案**
- published: 页面未印日期；内容含 2025 年口径（60 家机构 / 30 国）
- captured: 2026-11-14 via FetchURL
- 载体性质: 厂商自述经第三方目录收录。文体上是 `promotional`，但其中的人名/数字属可引事实
- 抓取形态: 正文主文提取；页面上的 Solutions 卡片被截断（`FI-connect` 与 `UCP Toolkit` 两段以省略号结尾），**截断处不可补写**
- 关键事实: 「As early as 2003, in Singapore, the majority of banks started adapting FinIQ」——**2003 年即首批银行采用之年**，这是 scope 名 `FinIQ-2003` 的依据（成立年为 2001，见 F）

## 补数记录

- 2026-11-14 尝试 WebSearch 补行业总量，返回 HTTP 429（月度配额用尽），**未取得外部行业数据**
- 因此本 scope 的全部市场数字只来自：`E`（SRP 台湾 Q1 2026）与 `D`（FinIQ 平台成交量，厂商口径）
- 与 `halo-2018` 的全球存量数字（`A-013` 约 3 万亿美元）对比时必须标注两者相隔 7 年且口径不同，不得直接相减或相除
- 2026-11-14 补记：FetchURL 取到 SRP Insights 索引页的简介文案（"Asia Pacific remains the largest structured products market by sales…"），**只有方向、无数值**。已作为〖外部数据〗写进报告第六节，**未入库为段**——页面简介不是可切段正文
## I

- file: `sources/I_deck_transcript.md`
- title: FinIQ 产品册（Click & Trade Products / Trading Support Products，20 页）
- 原件: `C:\work\gt\OptionAppWork\min_fractionable_unit\finiq\01.png`–`20.png`（20 张 PNG，外部目录只读）
- captured: 2026-11-14 via ReadMediaFile 逐页读图转录
- 载体性质: **一手**（厂商自出版产品册）。文体大部分为 `promotional`，界面截图承载的事实部分例外
- 覆盖: **逐页转录 20 页（01–20），20 个模块全部有正文**（2026-11-16 补齐原缺的 06 07 08 12 13 14 15 16 17 18 19 共 11 页）
- 转录边界: 文案逐字转录；**20 页界面截图内的小字也已逐字转录**（2026-11-16 第三次扩容，每页 2×2 裁切放大 2.2 倍读取）。截图本体仅 `699×393` 像素，转录里带 `[?]` 的字符不可引用为事实。另有三处结构性发现：03/04 两页共用同一张截图（03 页于 2026-11-16 14:16 换图后与 04 页像素相同；换图前是 02/03 同图）、版号分属 13.8.3 / 13.8.0 / 1.2.4.2 三个序列、登录时戳至少跨四个时点
- 段: `I-001`–`I-070`（原 30 段 + 2026-11-16 补 40 段），覆盖 01–20 全校验通过
- 一处观察: 截图左上角品牌为 `GATEWAY MARKETS`，与正文文案中的 FinIQ 字样不同。仅记录，不推断两者关系
- 图: 20 页各含一张真实界面截图，是本批语料唯一的界面级证据

---

## 外部补充数据（未入段台账，2026-11-16）

### 检索工具

内置 WebSearch 受账号月度配额限制（HTTP 429 `exceeded_current_quota_error`）。改用 `~/.agents/skills/web-search` + Tavily，两个 query 实测通过：

- `台湾 结构化产品 发行 规模 2026` → 10 条
- `亚太 结构化产品 市场规模 2026` → 10 条，其中 9 条为球阀／隐形眼镜／无人机等行业报告，**与结构化产品无关**，已弃用

命中率说明：中文关键词检索的噪声很高，两个 query 合计只有 1 条可用。

### 唯一可用外部来源

- file: 未落盘（转载汇编，页面正文随取随用）
- title: 亚洲主要结构化产品市场发展与实践
- url: https://www.cls.cn/detail/1681886
- author: 财联社（正文未署名）
- published: 页面未印日期；内容为 2023 年口径
- 数据源: 正文多处标注「根据 SRP 数据」
- 载体性质: **二手汇编**。SRP 是数据源，但本文不是 SRP 报告原文，数字未与 SRP 原报告逐项核对
- 取得的关键数字:
  - 2023 全球结构化产品发行总名义本金 **9,977.24 亿美元**
  - 2023 亚洲发行 **6,486.75 亿美元**，约占全球 **65%**；近五年亚洲保持全球 60% 以上
  - 韩国 2023 发行规模 **超过 1,400 亿美元**；2019 年韩国占亚太份额 **65%**
  - 香港近两年总发行规模稳定在 **800 亿美元之上**；自动敲入敲出占比最高 **81%**，近两年回落至 **48%**；股票篮子占 **60%**
  - 台湾在亚洲（不含中国大陆）份额由 2019 年 **10.58%** 升至 2023 年 **23.49%**
  - 日本 2022 年前发行规模基本维持在 **200 亿美元以上**；2023 年自动敲入敲出发行规模仅**不足 2 亿美元**
- 处置: 作 `〖外部数据〗` 引用，**不入段台账**——这是转载汇编，不是可逐字切分的原始研究正文；引用时必须写明「财联社汇编，数据源 SRP」
- 与 `E` 的关系: `E` 是 SRP 自有数据库的台湾单季数据（2026 Q1），本文是 2023 年四地年度数据。两者同源不同期，**不可相加、不可同比**

### CB Insights 口径提升

`foreign/finiq.md`（CB Insights 档案 + RocketReach + 补充）原先只作待核线索。2026-11-16 起，经确认后**提升为竞品分析的名单起点**：

- 可用: 五家竞品（Luma / Halo Investing / SIMON Markets / Leonteq / Virtus Partners）及其模式、总部、成立年
- 可用: 公司层面口径（成立 2001、注册 2000-12 前身 STARDATE、约 13 个办公室、400–463 人、年收入 $25M–100M、100+ 金融机构、25 家投行、2021 Q1 EQ Connect 单季撮合 250 亿美元）
- 仍受限: 该档案无单一作者、正文不可回源至 CB Insights 原页。**名单可用，强弱判断必须标 `〖判断〗`**
- 一处待核冲突: 档案记「2021 年 Q1 单季撮合 250 亿美元」，而 `D-001` 记「月流量 250 亿美元」（2025 年）。前者季度、后者月度，若两者都成立则四年增长约 3 倍；但也不排除其中一个口径被误记。**未解决，报告中标为待核**
- 一处待核冲突: 档案记「100+ 金融机构」，`H-002` 记「60 家机构」、覆盖 30 国。两个数相差近一倍，未见口径说明
