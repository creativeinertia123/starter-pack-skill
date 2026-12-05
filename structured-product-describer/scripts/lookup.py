#!/usr/bin/env python3
"""lookup.py — products.json 查询入口（模式0）。

用法:
  python lookup.py --list                     # 16个产品一览（族/市场环境/一句话）
  python lookup.py --product FCN              # 全字段卡片
  python lookup.py --product 凤凰 --term 敲入观察日
  python lookup.py --term 派息票息            # 横向对比某属性
  python lookup.py --family A                 # 按族列成员
  python lookup.py --market 震荡市            # 按市场环境过滤
"""
import argparse
import json
import pathlib
import sys

DATA = json.loads((pathlib.Path(__file__).resolve().parent.parent / "references" / "products.json").read_text(encoding="utf-8"))
PRODS = DATA["products"]
FAMS = DATA["families"]


def find(name):
    if name in PRODS:
        return name
    for k, v in PRODS.items():
        if name in v["aliases"] or name in k:
            return k
    return None


def card(name):
    p = PRODS[name]
    f = FAMS[p["family"]]
    lines = ["== %s（id %d）[%s] ==" % (name, p["id"], f["name"]),
             "别称: %s" % "、".join(p["aliases"]) if p["aliases"] else "别称: 无",
             "适合市场环境: %s" % p["market"],
             "三维度(%s): %s" % (p["family"], " / ".join(f["dims"])),
             "描述: %s" % p["desc"],
             "特点: %s" % p["features"], "-- 条款要素 --"]
    for k, v in p["terms"].items():
        lines.append("  %s: %s" % (k, v))
    lines.append("(未列出的要素该产品不涉及)")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--product")
    ap.add_argument("--term")
    ap.add_argument("--family", choices=["A", "B", "C", "D"])
    ap.add_argument("--market")
    args = ap.parse_args()

    if args.list:
        for k, v in PRODS.items():
            print("%-14s [%s] %-8s %s" % (k, v["family"], v["market"], v["desc"][:36] + "..."))
        return
    if args.family:
        f = FAMS[args.family]
        print("%s | 三维度: %s" % (f["name"], " / ".join(f["dims"])))
        for m in f["members"]:
            p = PRODS[m]
            print("  %-14s %s" % (m, p["desc"][:44]))
        return
    if args.market:
        hits = [k for k, v in PRODS.items() if args.market in v["market"]]
        print("市场环境含[%s]: %s" % (args.market, "、".join(hits) if hits else "无匹配"))
        return
    if args.term and not args.product:
        print("== 属性横向对比: %s ==" % args.term)
        found = False
        for k, v in PRODS.items():
            if args.term in v["terms"]:
                print("  %-14s %s" % (k, v["terms"][args.term]))
                found = True
            elif args.term in DATA["meta"]["attribute_schema"]:
                pass
        if not found:
            print("  所有产品该要素均为'无'或属性名不存在，请核对属性名")
        return
    if args.product:
        name = find(args.product)
        if not name:
            print("未收录该产品: %s -> 【待归档】，拆完后用 decompose.py 落账" % args.product)
            sys.exit(2)
        if args.term:
            p = PRODS[name]
            if args.term in p["terms"]:
                print("%s · %s: %s" % (name, args.term, p["terms"][args.term]))
            else:
                print("%s 不涉及要素[%s]（该要素为'无'）" % (name, args.term))
        else:
            print(card(name))
        return
    ap.print_help()


if __name__ == "__main__":
    main()
