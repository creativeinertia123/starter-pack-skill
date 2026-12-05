#!/usr/bin/env python3
"""decompose.py — 三维拆解卡片 + 落账（模式A）。

用法:
  python decompose.py --name 伯根地雪球 --family A \
      --d1 "做市: ..." --d2 "固收: ..." --d3 "贴水: ..." --risk "..." --scene "..."
维度名随族自动标注：
  A=做市/固收/贴水  B=保护腿/卖权收租/观点变现  C=权利金收支/触发条件/收益形态(离散期权)  D=腿结构/净权利金/对冲功能
"""
import argparse
import datetime
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER = ROOT / "memory" / "structure-ledger.md"
DATA = json.loads((ROOT / "references" / "products.json").read_text(encoding="utf-8"))
FAMS = DATA["families"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--family", choices=["A", "B", "C", "D"], required=True)
    ap.add_argument("--d1", required=True)
    ap.add_argument("--d2", required=True)
    ap.add_argument("--d3", required=True)
    ap.add_argument("--risk", default="待补")
    ap.add_argument("--scene", default="待补")
    ap.add_argument("--note", default="")
    args = ap.parse_args()

    f = FAMS[args.family]
    dims = [args.d1, args.d2, args.d3]
    dims = []
    for label, d in zip(f["dims"], [args.d1, args.d2, args.d3]):
        for cand in {label, label.split("(")[0]}:
            d = re.sub(r"^%s[:：]\s*" % re.escape(cand), "", d)
        dims.append(d.strip())
    pending = ["维度%d" % (i + 1) for i, d in enumerate(dims) if ("待" in d) or (not d.strip())]
    today = datetime.date.today().isoformat()

    card = ["### %s %s [%s]" % (today, args.name, f["name"])]
    for label, d in zip(f["dims"], dims):
        card.append("- %s: %s" % (label, d))
    card += ["- 风险镜像: %s" % args.risk, "- 客户场景: %s" % args.scene]
    if args.note:
        card.append("- 备注: %s" % args.note)
    if pending:
        card.append("- 【待归档】: %s -> 蒸馏时重点处理" % ", ".join(pending))
    card.append("")

    with LEDGER.open("a", encoding="utf-8") as f2:
        f2.write("\n".join(card))
    print("\n".join(card))
    print("\n[daemon] 已落账 %s；台账共 %d 条（新增满5条或有待归档时运行 distill.py）"
          % (LEDGER.relative_to(ROOT), LEDGER.read_text(encoding="utf-8").count("### ")))


if __name__ == "__main__":
    main()
