#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""detail-research 第二轴（move）的进化引擎。

只读 moves/moves.yaml，只往 proposals/ 写提案。永不写入 moves.yaml。
用法：
    python scripts/moves.py --lint        # 校验 segments/mapping 记录契约，无副作用
    python scripts/moves.py --dry-run     # 覆盖率快照 + 提案预览，不落盘
    python scripts/moves.py               # 落盘到 proposals/
    python scripts/moves.py --self-test   # 用合成数据自检聚类与门禁
"""

import argparse
import datetime as dt
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YAML = os.path.join(ROOT, "moves", "moves.yaml")
SEGS = os.path.join(ROOT, "memory", "segments.jsonl")
MAPS = os.path.join(ROOT, "memory", "mapping.jsonl")
SRCD = os.path.join(ROOT, "sources")
PROPD = os.path.join(ROOT, "proposals")

SOURCE_FILES = {"A": "A_up.md", "B": "B_mid.md", "C": "C_down.md",
                "D": "D_srp_2025.md", "E": "E_srp_taiwan.md",
                "F": "F_finews_laka.md", "H": "H_wealthmosaic_vendor.md",
                "I": "I_deck_transcript.md"}

REQUIRED_SEG = ["seg_id", "source", "group", "section", "kind", "verbatim", "claim", "stance", "captured_at"]
FORBIDDEN_SEG = ["move", "move_id", "unit", "unit_id", "importance", "priority", "score"]
KINDS = {"claim", "figure", "heading", "boilerplate"}
STANCES = {"factual", "evaluative", "normative", "promotional"}


def jload(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except ValueError as e:
                raise SystemExit("%s:%d JSON 解析失败: %s" % (os.path.basename(path), n, e))
    return out


def load_move_set():
    with open(YAML, encoding="utf-8") as f:
        d = yaml.safe_load(f)
    d["_by_id"] = {m["id"]: m for m in d["moves"]}
    return d


def norm(s):
    return re.sub(r"\s+", "", s)


def lint(segs, maps, move_set):
    errs, warns = [], []
    ids = set()
    src_cache = {}
    for s in segs:
        sid = s.get("seg_id", "<无 id>")
        for k in REQUIRED_SEG:
            if k not in s or s[k] in (None, ""):
                errs.append("%s 缺字段 %s" % (sid, k))
        for k in FORBIDDEN_SEG:
            if k in s:
                errs.append("%s 出现禁写字段 %s（采集阶段不许贴标签）" % (sid, k))
        if sid in ids:
            errs.append("%s 重复的 seg_id" % sid)
        ids.add(sid)
        if s.get("kind") not in KINDS:
            errs.append("%s kind 非法: %r" % (sid, s.get("kind")))
        if s.get("stance") not in STANCES:
            errs.append("%s stance 非法: %r" % (sid, s.get("stance")))
        vb = s.get("verbatim") or ""
        if len(vb) > 120:
            errs.append("%s verbatim %d 字，超过 120 上限" % (sid, len(vb)))
        if s.get("kind") == "claim":
            src = s.get("source")
            if src not in src_cache:
                p = os.path.join(SRCD, SOURCE_FILES.get(src, ""))
                src_cache[src] = norm(open(p, encoding="utf-8").read()) if os.path.exists(p) else ""
            if not src_cache[src]:
                errs.append("%s 源文件缺失: %s" % (sid, src))
            elif norm(vb) not in src_cache[src]:
                errs.append("%s verbatim 在 %s 中找不到逐字依据（禁止改写）" % (sid, src))
        cl = s.get("claim") or ""
        for bad in ("很重要", "值得关注", "非常重要", "具有意义"):
            if bad in cl:
                errs.append("%s claim 含不可证伪评语「%s」" % (sid, bad))

    seen = set()
    for m in maps:
        sid = m.get("seg_id")
        if sid not in ids:
            errs.append("mapping 指向不存在的段 %s" % sid)
        if m.get("move") not in move_set["_by_id"]:
            errs.append("%s move 不在当前 move 集: %r" % (sid, m.get("move")))
        sec = m.get("secondary")
        if sec and sec not in move_set["_by_id"]:
            errs.append("%s secondary move 不存在: %r" % (sid, sec))
        if sec and sec == m.get("move"):
            warns.append("%s 主要与次要 move 相同" % sid)
        if m.get("unit") and not m.get("unit_version"):
            warns.append("%s 有 unit 但无 unit_version" % sid)
        key = (sid, m.get("move_version"))
        if key in seen:
            warns.append("%s 在同一 move 版本下有重复映射行（只取最后一条）" % sid)
        seen.add(key)

    last = latest(maps)
    unmapped = [s for s in segs if s["seg_id"] not in last and s.get("kind") == "claim"]
    for s in unmapped:
        warns.append("%s 无映射，进候选池" % s["seg_id"])
    return errs, warns


def latest(maps):
    out = {}
    for m in sorted(maps, key=lambda x: x.get("mapped_at", "")):
        out[m["seg_id"]] = m
    return out


def coverage(segs, maps, move_set):
    last = latest(maps)
    seg_by_id = {s["seg_id"]: s for s in segs}
    claims = [s for s in segs if s.get("kind") == "claim"]
    rows = []
    for mid, m in move_set["_by_id"].items():
        hit = [s for sid, s in seg_by_id.items()
               if sid in last and last[sid].get("move") == mid and s.get("kind") == "claim"]
        sec_hit = [sid for sid, s in seg_by_id.items()
                   if sid in last and last[sid].get("secondary") == mid and s.get("kind") == "claim"]
        groups = {s["group"] for s in hit}
        rows.append({
            "id": mid,
            "name": m["name"],
            "status": m.get("status"),
            "segments": len(hit),
            "secondary": len(sec_hit),
            "groups": len(groups),
            "cov_seg": round(len(hit) / len(claims), 3) if claims else 0.0,
            "cov_group": round(len(groups) / max(1, len({s["group"] for s in claims})), 3),
        })
    rows.sort(key=lambda r: -r["segments"])
    return rows, claims


def proposals(rows, move_set, n_independent):
    pol = move_set["policy"]
    floor = pol["min_independent_sources"]
    out = []
    if n_independent < floor:
        return out, "独立来源数 %d < %d，不下判定" % (n_independent, floor)

    for r in rows:
        if r["cov_seg"] < pol["demote_coverage"] and r["secondary"] == 0:
            out.append({
                "op": "demote", "move": r["id"],
                "why": "覆盖率 %.2f < %.2f 且无段将其作为次要动作" % (r["cov_seg"], pol["demote_coverage"]),
                "action": "降级为修辞段落，移出量尺",
            })

    byid = {r["id"]: r for r in rows}
    ids = sorted(byid)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ra, rb = byid[a], byid[b]
            if ra["segments"] == 0 or rb["segments"] == 0:
                continue
            sig = sig_overlap(move_set["_by_id"][a], move_set["_by_id"][b])
            if sig >= pol["merge_signature_overlap"]:
                out.append({
                    "op": "merge", "move": [a, b],
                    "why": "签名重叠 %.2f ≥ %.2f；段集合重叠需人工核" % (sig, pol["merge_signature_overlap"]),
                    "action": "合并为单一 move，重跑映射",
                })
    out.sort(key=lambda p: (p["op"], str(p["move"])))
    return out, "%d 个独立来源，达到判定门槛" % n_independent


STOP = set("的了和与或是一个这那就都也很在有为对从把被其之而及等以于")


def tokens(s):
    return {ch for ch in (s or "") if ch not in STOP and not ch.isspace()}


def sig_overlap(a, b):
    ia, ib = tokens(a.get("input_object")), tokens(b.get("input_object"))
    oa, ob = tokens(a.get("output_object")), tokens(b.get("output_object"))

    def jac(x, y):
        return len(x & y) / len(x | y) if (x or y) else 0.0

    return round(0.4 * jac(ia, ib) + 0.6 * jac(oa, ob), 4)


def render(rows, props, gate, move_set, n_seg):
    today = dt.date.today().isoformat()
    L = []
    L.append("# move 集进化提案 · %s" % today)
    L.append("")
    L.append("- move 集版本：`%s`（%s）" % (move_set["version"], move_set.get("status")))
    L.append("- 段记录：%d 条" % n_seg)
    L.append("- 判定：%s" % gate)
    L.append("- 提案条数：%d" % len(props))
    L.append("")
    L.append("> 本文件由 `scripts/moves.py` 生成，只提案不改 `moves/moves.yaml`。")
    L.append("> 采纳后由人手动 bump 版本并记 `memory/evolution-log.md`。")
    L.append("")
    L.append("## 覆盖率快照")
    L.append("")
    L.append("| move | 名称 | 段数 | 次要 | 独立来源 | 段占比 | 来源占比 | 状态 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in rows:
        L.append("| %s | %s | %d | %d | %d | %.2f | %.2f | %s |" % (
            r["id"], r["name"], r["segments"], r["secondary"], r["groups"],
            r["cov_seg"], r["cov_group"], r["status"]))
    L.append("")
    L.append("## 提案")
    L.append("")
    if not props:
        L.append("未达任何变更阈值，move 集保持不变。")
    for p in props:
        L.append("### %s · %s" % (p["op"], p["move"]))
        L.append("- 依据：%s" % p["why"])
        L.append("- 动作：%s" % p["action"])
        L.append("- 复核：待人工判定采纳 / 驳回 / 先调阈值")
        L.append("")
    return "\n".join(L) + "\n"


def self_test():
    ok = []

    def check(name, cond):
        ok.append((name, bool(cond)))

    pol = {"min_independent_sources": 3, "demote_coverage": 0.2,
           "merge_signature_overlap": 0.75}
    ms = {"policy": pol, "version": "t", "moves": [
        {"id": "MA", "name": "a", "status": "draft",
         "input_object": "痛点清单 自身定义", "output_object": "因果机制 某改善"},
        {"id": "MB", "name": "b", "status": "draft",
         "input_object": "痛点清单 自身定义", "output_object": "因果机制 某改善"},
        {"id": "MC", "name": "c", "status": "draft",
         "input_object": "一个名词", "output_object": "结构拆解"},
    ]}
    ms["_by_id"] = {m["id"]: m for m in ms["moves"]}

    # 1. 样本不足不下判定
    rows = [{"id": "MC", "name": "c", "status": "draft", "segments": 0,
             "secondary": 0, "groups": 0, "cov_seg": 0.0, "cov_group": 0.0}]
    props, gate = proposals(rows, ms, n_independent=1)
    check("样本不足(1<3)时零提案", props == [])

    # 2. 样本充足时，零覆盖无次要 → demote
    props, _ = proposals(rows, ms, n_independent=5)
    check("覆盖率 0 且无次要 → demote", any(p["op"] == "demote" for p in props))

    # 3. 有次要动作则不许 demote
    rows2 = [dict(rows[0], secondary=2)]
    props, _ = proposals(rows2, ms, n_independent=5)
    check("有次要动作时不 demote", not any(p["op"] == "demote" for p in props))

    # 4. 签名全同 → merge
    check("签名全同触发 merge", sig_overlap(ms["moves"][0], ms["moves"][1]) >= 0.75)

    # 5. 签名不同不触发 merge
    check("签名不同不触发 merge", sig_overlap(ms["moves"][0], ms["moves"][2]) < 0.75)

    # 6. 采集阶段禁写标签字段被抓到
    bad = [{"seg_id": "X-1", "source": "A", "group": "g1", "section": "01", "kind": "claim",
            "verbatim": "x", "claim": "x", "stance": "factual",
            "captured_at": "2026-01-01", "move": "M01"}]
    errs, _ = lint(bad, [], ms)
    check("禁写字段 move 被抓到", any("禁写字段" in e for e in errs))

    # 7. 不可证伪评语被抓到
    bad2 = [{"seg_id": "X-2", "source": "A", "group": "g1", "section": "01", "kind": "claim",
             "verbatim": "x", "claim": "这点很重要", "stance": "factual",
             "captured_at": "2026-01-01"}]
    errs, _ = lint(bad2, [], ms)
    check("不可证伪评语被抓到", any("不可证伪" in e for e in errs))

    # 8. 改写原文被抓到
    bad3 = [{"seg_id": "X-3", "source": "A", "group": "g1", "section": "01", "kind": "claim",
             "verbatim": "这句话不在原文里", "claim": "x", "stance": "factual",
             "captured_at": "2026-01-01"}]
    errs, _ = lint(bad3, [], ms)
    check("verbatim 无逐字证据被抓到", any("找不到逐字依据" in e for e in errs))

    # 9. 同一系列三篇仍只算 1 个独立来源——这是本轴最容易犯的计数错误
    same = [{"seg_id": "S-%d" % i, "source": k, "group": "same-series", "section": "01",
             "kind": "claim", "verbatim": "x", "claim": "x", "stance": "factual",
             "captured_at": "2026-01-01"} for i, k in enumerate(["A", "B", "C"])]
    n_ind = len({s["group"] for s in same})
    check("同系列三篇只计 1 个独立来源", n_ind == 1)

    # 10. 缺 group 字段被抓到
    bad4 = [{"seg_id": "X-4", "source": "A", "section": "01", "kind": "claim",
             "verbatim": "x", "claim": "x", "stance": "factual",
             "captured_at": "2026-01-01"}]
    errs, _ = lint(bad4, [], ms)
    check("缺 group 被抓到", any("缺字段 group" in e for e in errs))

    fails = [n for n, c in ok if not c]
    for n, c in ok:
        print(("  PASS  " if c else "  FAIL  ") + n)
    if fails:
        print("\n自检失败 %d 项" % len(fails))
        return 1
    print("\n自检通过 %d 项" % len(ok))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lint", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()

    move_set = load_move_set()
    segs = jload(SEGS)
    maps = jload(MAPS)
    errs, warns = lint(segs, maps, move_set)

    for w in warns:
        print("WARN  " + w)
    for e in errs:
        print("ERROR " + e)
    if errs:
        print("\n记录契约校验失败 %d 条，先修数据再谈进化。" % len(errs))
        return 1
    print("记录契约校验通过：%d 段 / %d 映射，0 错误，%d 提示。" % (len(segs), len(maps), len(warns)))
    if args.lint:
        return 0

    rows, claims = coverage(segs, maps, move_set)
    n_ind = len({s["group"] for s in claims})
    props, gate = proposals(rows, move_set, n_ind)
    text = render(rows, props, gate, move_set, len(segs))

    print("")
    print("move 覆盖率（段占比）：")
    for r in rows:
        print("  %s %-6s 段 %2d  次要 %d  独立来源 %d  %.2f" % (
            r["id"], r["name"], r["segments"], r["secondary"], r["groups"], r["cov_seg"]))
    print("\n" + gate + "；提案 %d 条。" % len(props))

    if args.dry_run:
        return 0

    os.makedirs(PROPD, exist_ok=True)
    n = len([f for f in os.listdir(PROPD) if f.startswith("PR-")]) + 1
    p = os.path.join(PROPD, "PR-%03d-%s.md" % (n, dt.date.today().isoformat()))
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("已写入 " + p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
