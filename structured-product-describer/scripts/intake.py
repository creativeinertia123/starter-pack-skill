#!/usr/bin/env python3
"""intake.py — 客户原话 -> 族判断 + 需求假设卡 + 问题清单（模式B）。

用法:
  python intake.py "客户想要高票息，又怕跌，最好保本"
  python intake.py --file quote.txt
"""
import argparse
import datetime
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VOCAB = ROOT / "memory" / "client-vocabulary.md"

RULES = [
    ("票息|派息|高息|固息", "族A 派息票据", "要票息 -> 先算卖波动率的预算"),
    ("雪球|FCN|凤凰|DCN|定息", "族A", "敲入敲出结构：确认敲入/敲出价与观察频率"),
    ("敲入|敲出", "通用", "必问：障碍水平、观察频率（每日/每月）、敲入后形态"),
    ("保本|本金安全|不能亏|保本保息", "族B 保本参与", "保本是第一约束，增强收益靠卖权"),
    ("安全气囊|airbag|缓冲", "族B", "安全气囊：敲入价=缓冲带，参与率与敲入价可互换调权利金"),
    ("助推器|booster|参与率|杠杆", "族B", "助推器/累购类：高参与率的代价是什么腿"),
    ("累购|accumulator|折价建仓|低价买", "族D 组合对冲", "累购：2倍杠杆+敲出，确认接货意愿"),
    ("二元|digital|一触即付|固定收益|鲨鱼鳍|单鲨|敲出", "族C 离散期权", "二元/鲨鱼鳍类：只要固定赔付或障碍条件，观点=触发概率"),
    ("对冲|锁价|保护| collar|领式|领口", "族D", "领式/保护性看跌：现货敞口多大、放弃上行的底线在哪"),
    ("风险逆转|risk reversal", "族D", "风险逆转：零成本=放弃保险，盈亏都无界"),
    ("零成本|零权利金", "通用", "零成本必有牺牲的凸性，向客户点破放弃了什么"),
    ("看涨|看多|上涨|抄底", "通用", "方向观点：行权价/障碍设置在哪"),
    ("美元|换汇|外币", "族B 双币参照", "双币：换汇需求本身就是溢价来源"),
    ("流动性|提前终止|赎回", "通用", "必问：期限与流动性约束"),
    ("亚式|均价|平均价格", "族C", "亚式：确认定价频率与平均方法"),
]
QUESTIONS = [
    "挂钩标的与币种？",
    "期限与流动性（能否持有到期）？",
    "保本比例或可承受最大亏损？最差结果能否接受（接货/收益归零）？",
    "观点是什么（震荡/看涨/区间震荡），愿意放弃什么（上行/保险/深跌保护）？",
    "收益预期与预算（票息/参与率/行权收益）？",
    "如果是组合对冲：现货敞口多大、两腿行权价各设在哪？",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text", nargs="?", help="客户原话")
    ap.add_argument("--file", help="从文件读取")
    args = ap.parse_args()
    text = (pathlib.Path(args.file).read_text(encoding="utf-8") if args.file
            else args.text if args.text else sys.stdin.read()).strip()
    if not text:
        ap.error("需要提供客户原话")

    hits = [(fam, dim) for pat, fam, dim in RULES if re.search(pat, text, re.IGNORECASE)]
    fams = sorted({fam for fam, _ in hits})

    print("== 需求假设卡 ==")
    print("客户原话: %s" % text)
    print("初步族判断: %s" % (" / ".join(fams) if fams else "信息不足，先问问题"))
    for _, dim in hits:
        print("  - %s" % dim)
    print("\n== 待确认问题清单 ==")
    for i, q in enumerate(QUESTIONS, 1):
        print("%d. %s" % (i, q))

    today = datetime.date.today().isoformat()
    entry = ["### %s 客户原话" % today, "> %s" % text,
             "- 命中: %s" % (" / ".join(fams) if fams else "无"),
             "- 假设: %s" % ("；".join(dim for _, dim in hits) if hits else "待访谈"), ""]
    with VOCAB.open("a", encoding="utf-8") as f:
        f.write("\n".join(entry))
    print("\n[daemon] 已落账 %s" % VOCAB.relative_to(ROOT))


if __name__ == "__main__":
    main()
