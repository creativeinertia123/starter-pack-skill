#!/usr/bin/env python3
"""distill.py — 蒸馏触发检查（模式C）。

检查 structure-ledger.md：
- 统计 ### 条目总数与其中含【待归档】的条目
- 新增满 5 条或有待归档 -> 提示合并进 references/dimensions.md，并自动记 evolution-log
- 蒸馏的正文合并由 agent 完成；本脚本只负责触发与记账（daemon 的机械部分）
"""
import datetime
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER = ROOT / "memory" / "structure-ledger.md"
LOG = ROOT / "memory" / "evolution-log.md"


def main():
    text = LEDGER.read_text(encoding="utf-8")
    entries = [e for e in text.split("### ") if e.strip()]
    total = len(entries)
    pending = [e.split("\n")[0] for e in entries if "【待归档】" in e]
    last_marker = text.count("<!-- distilled -->")
    new_since = total - last_marker

    print("台账共 %d 条；上次蒸馏后新增 %d 条" % (total, new_since))
    if pending:
        print("【待归档】条目:")
        for p in pending:
            print("  - %s" % p)
    else:
        print("无待归档条目")

    if new_since >= 5 or pending:
        today = datetime.date.today().isoformat()
        entry = ["### %s 蒸馏触发" % today,
                 "- 触发条件: 新增 %d 条%s" % (new_since, "，含待归档 %d 条" % len(pending) if pending else ""),
                 "- agent 动作: 把新结构的共性规则合并进 references/dimensions.md 横向规律区或对应族表；",
                 "  待归档条目的未解要素写入开放问题区；合并后在本文件记录合并摘要。", ""]
        with LOG.open("a", encoding="utf-8") as f:
            f.write("\n".join(entry))
        with LEDGER.open("a", encoding="utf-8") as f:
            f.write("\n<!-- distilled -->\n")
        print("\n[daemon] 已记 evolution-log 并打蒸馏标记")
    else:
        print("未达蒸馏条件（新增<5且无待归档），继续积累")


if __name__ == "__main__":
    main()
