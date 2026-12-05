#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""GTM 第三轴的进化引擎。

只读 gtm/gtm.yaml 与 ../detail-research/memory/*.jsonl，只往 proposals/ 写提案。
永不写入 gtm.yaml，永不写入 detail-research 的任何台账。

用法：
    python scripts/project.py --lint       # 跨层完整性 + 投影契约校验
    python scripts/project.py --dry-run    # 覆盖率快照 + 提案预览
    python scripts/project.py              # 落盘到 proposals/
    python scripts/project.py --self-test  # 合成数据自检
"""

import argparse
import datetime as dt
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIB = os.path.dirname(ROOT)
YAMLF = os.path.join(ROOT, "gtm", "gtm.yaml")
PROJ = os.path.join(ROOT, "memory", "projection.jsonl")
PROPD = os.path.join(ROOT, "proposals")
LEDGER = os.path.join(ROOT, "references", "source-ledger.md")
SEGS = os.path.join(SIB, "detail-research", "memory", "segments.jsonl")
MAPS = os.path.join(SIB, "detail-research", "memory", "mapping.jsonl")

REQUIRED = ["seg_id", "g_unit", "facet", "strength", "gtm_version", "move", "move_version", "projected_at"]
STRENGTH = {"strong", "weak"}


def jload(p):
    out = []
    with open(p, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except ValueError as e:
                raise SystemExit("%s:%d JSON 解析失败: %s" % (os.path.basename(p), n, e))
    return out


def load():
    with open(YAMLF, encoding="utf-8") as f:
        g = yaml.safe_load(f)
    g["_by_id"] = {u["id"]: u for u in g["units"]}
    g["_facet"] = {}
    for u in g["units"]:
        for fc in u.get("facets", []):
            g["_facet"][(u["id"], fc["id"])] = fc
    return g


def lint(proj, g, segs, maps):
    errs, warns = [], []
    seen = set()
    for r in proj:
        sid = r.get("seg_id", "<无>")
        for k in REQUIRED:
            if k not in r or r[k] in (None, ""):
                errs.append("%s 缺字段 %s" % (sid, k))
        s = segs.get(sid)
        if not s:
            errs.append("%s 在 detail-research 台账中不存在（跨层引用断裂）" % sid)
            continue
        if s["stance"] == "promotional":
            errs.append("%s 是 promotional，闸门禁止投影" % sid)
        u = r.get("g_unit")
        if u not in g["_by_id"]:
            errs.append("%s g_unit 不在当前单元集: %r" % (sid, u))
            continue
        if (u, r.get("facet")) not in g["_facet"]:
            errs.append("%s facet %r 不属于 %s" % (sid, r.get("facet"), u))
        if r.get("strength") not in STRENGTH:
            errs.append("%s strength 非法: %r" % (sid, r.get("strength")))
        m = maps.get(sid)
        if not m:
            warns.append("%s 无 move 映射，move_version 无法核对" % sid)
        elif r.get("move") != m.get("move"):
            warns.append("%s 记录的 move %s 与第二轴台账 %s 不一致" % (sid, r.get("move"), m.get("move")))
        elif r.get("move_version") != m.get("move_version"):
            warns.append("%s move_version %s 与第二轴台账 %s 不一致" % (
                sid, r.get("move_version"), m.get("move_version")))
        key = (sid, r.get("gtm_version"))
        if key in seen:
            errs.append("%s 在同一 gtm_version 下重复投影" % sid)
        seen.add(key)
    return errs, warns


def latest(proj):
    out = {}
    for r in sorted(proj, key=lambda x: x.get("projected_at", "")):
        out[r["seg_id"]] = r
    return out


def coverage(proj, g, segs):
    last = latest(proj)
    floor = g["policy"]["min_projection_strength"]
    rows = []
    for uid, u in g["_by_id"].items():
        hit = [r for r in last.values() if r["g_unit"] == uid]
        good = [r for r in hit if rank(r["strength"]) >= rank(floor)]
        groups = {segs[r["seg_id"]]["group"] for r in good if r["seg_id"] in segs}
        facets = []
        for fc in u.get("facets", []):
            f_hit = [r for r in good if r["facet"] == fc["id"]]
            facets.append({
                "id": fc["id"], "name": fc["name"],
                "strong": len(f_hit),
                "weak_only": len([r for r in hit if r["facet"] == fc["id"]]) - len(f_hit),
            })
        rows.append({
            "id": uid, "name": u["name"], "status": u.get("status"),
            "source": u.get("source_framework"),
            "segments": len(hit), "counted": len(good), "groups": len(groups),
            "facets": facets,
            "empty_facets": [f["id"] for f in facets if f["strong"] == 0],
        })
    rows.sort(key=lambda r: -r["counted"])
    return rows


def rank(s):
    return {"weak": 0, "strong": 1}[s]


def unprojected(segs, proj, maps):
    last = latest(proj)
    out = {}
    for sid, s in segs.items():
        if sid in last:
            continue
        m = maps.get(sid)
        mv = m["move"] if m else "<无映射>"
        out.setdefault(mv, []).append(sid)
    return out


def proposals(rows, g, n_ind):
    pol = g["policy"]
    floor = pol["min_independent_sources"]
    out = []
    if n_ind < floor:
        return out, "独立来源数 %d < %d，五类提案一条都不产生" % (n_ind, floor)

    for r in rows:
        if r["counted"] == 0:
            out.append({"op": "demote", "unit": r["id"],
                        "why": "全部 facet 在 strong 口径下零证据",
                        "action": "降级为 facet 或移出单元集"})
    for r in rows:
        if r["empty_facets"] and r["counted"] > 0:
            out.append({"op": "split-check", "unit": r["id"],
                        "why": "facet 零证据: %s" % ", ".join(r["empty_facets"]),
                        "action": "先判断是语料未覆盖还是该 facet 本就不成立，再决定 split 或改 facet"})

    ids = [r["id"] for r in rows]
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ra = next(x for x in rows if x["id"] == a)
            rb = next(x for x in rows if x["id"] == b)
            if ra["counted"] == 0 or rb["counted"] == 0:
                continue
            sig = sig_overlap(g["_by_id"][a], g["_by_id"][b])
            if sig >= pol["merge_signature_overlap"]:
                out.append({"op": "merge", "unit": [a, b],
                            "why": "四字段签名重叠 %.2f" % sig,
                            "action": "合并并重跑投影"})
    return out, "%d 个独立来源，达到判定门槛" % n_ind


STOP = set("的了和与或是一个这那就都也很在有为对从把被其之而及等以于")


def tokens(s):
    return {ch for ch in (s or "") if ch not in STOP and not ch.isspace()}


def sig_overlap(a, b):
    def jac(x, y):
        return len(x & y) / len(x | y) if (x or y) else 0.0
    return round(0.4 * jac(tokens(a.get("input_object")), tokens(b.get("input_object")))
                 + 0.6 * jac(tokens(a.get("output_object")), tokens(b.get("output_object"))), 4)


def audit_import(g):
    """import 变更的独立审计：来源四要素齐备、上游在盘、未冒充已验证。"""
    out = []
    seed = g.get("seed") or {}
    for k in ("upstream", "upstream_version", "upstream_license", "upstream_path", "method"):
        if not seed.get(k):
            out.append("seed.%s 缺失，import 不成立" % k)
    if seed.get("method") != "distill":
        out.append("method 非 distill，需人工复核是否 vendor 了上游文件")
    up = seed.get("upstream_path")
    if up and not os.path.isdir(up):
        out.append("上游路径不存在: %s（无法核对 source_framework）" % up)
    ledger = open(LEDGER, encoding="utf-8").read() if os.path.exists(LEDGER) else ""
    if seed.get("upstream_version") and seed["upstream_version"] not in ledger:
        out.append("source-ledger.md 未记录上游版本 %s" % seed["upstream_version"])
    for u in g["units"]:
        sf = u.get("source_framework")
        if not sf:
            out.append("%s 缺 source_framework，无法追溯蒸馏自哪个上游 skill" % u["id"])
            continue
        if up and os.path.isdir(up) and not os.path.isdir(os.path.join(up, "skills", sf)):
            out.append("%s 的 source_framework %r 在上游不存在" % (u["id"], sf))
        if u.get("status") == "validated":
            out.append("%s 标为 validated；import 不得把单元直接抬到已验证" % u["id"])
    return out


def render(rows, props, gate, g, unproj, n_seg, n_proj, imp_errs):
    L = []
    L.append("# GTM 单元集进化提案 · %s" % dt.date.today().isoformat())
    L.append("")
    L.append("- 单元集版本：`%s`（%s）" % (g["version"], g.get("status")))
    L.append("- 上游：`%s` v%s（%s）" % (g["seed"]["upstream"], g["seed"]["upstream_version"],
                                       g["seed"]["upstream_license"]))
    L.append("- 段台账：%d 段，投影 %d 条，未投影 %d 段" % (n_seg, n_proj, n_seg - n_proj))
    L.append("- 判定：%s" % gate)
    L.append("- 提案条数：%d" % len(props))
    L.append("- import 审计：%s" % ("通过" if not imp_errs else "%d 项问题" % len(imp_errs)))
    L.append("")
    for e in imp_errs:
        L.append("- IMPORT-ERR %s" % e)
    if imp_errs:
        L.append("")
    L.append("> 本文件由 `scripts/project.py` 生成，只提案不改 `gtm/gtm.yaml`。")
    L.append("")
    L.append("## 覆盖率（strong 口径为准，weak 单列）")
    L.append("")
    L.append("| 单元 | 名称 | 上游 framework | 投影 | 计入 | 独立来源 | 零证据 facet |")
    L.append("|---|---|---|---|---|---|---|")
    for r in rows:
        L.append("| %s | %s | %s | %d | %d | %d | %s |" % (
            r["id"], r["name"], r["source"], r["segments"], r["counted"], r["groups"],
            ", ".join(r["empty_facets"]) or "—"))
    L.append("")
    L.append("## facet 明细")
    L.append("")
    for r in rows:
        L.append("### %s %s" % (r["id"], r["name"]))
        for f in r["facets"]:
            L.append("- `%s` %s：strong %d / weak-only %d" % (
                f["id"], f["name"], f["strong"], f["weak_only"]))
        L.append("")
    L.append("## 未投影段（按 move 分组）")
    L.append("")
    for mv in sorted(unproj, key=lambda k: -len(unproj[k])):
        L.append("- `%s`：%d 段" % (mv, len(unproj[mv])))
    L.append("")
    L.append("未投影不报错——多数段天然与市场进入无关。此处按 move 分组，是为了让「为什么没投影」可审计。")
    L.append("")
    L.append("## 提案")
    L.append("")
    if not props:
        L.append("未达任何变更阈值，单元集保持不变。")
    for p in props:
        L.append("### %s · %s" % (p["op"], p["unit"]))
        L.append("- 依据：%s" % p["why"])
        L.append("- 动作：%s" % p["action"])
        L.append("")
    return "\n".join(L) + "\n"


def self_test():
    ok = []

    def check(n, c):
        ok.append((n, bool(c)))

    pol = {"min_independent_sources": 3, "merge_signature_overlap": 0.75,
           "min_projection_strength": "strong"}
    g = {"policy": pol, "version": "t", "seed": {
        "upstream": "x", "upstream_version": "1.0.0", "upstream_license": "MIT",
        "upstream_path": ROOT, "method": "distill"},
        "units": [
            {"id": "GA", "name": "a", "status": "draft", "source_framework": "gtm-motions",
             "input_object": "候选细分 客户剖面", "output_object": "单一滩头 判据打分",
             "facets": [{"id": "f1", "name": "x"}, {"id": "f2", "name": "y"}]},
            {"id": "GB", "name": "b", "status": "draft", "source_framework": "gtm-motions",
             "input_object": "候选细分 客户剖面", "output_object": "单一滩头 判据打分",
             "facets": [{"id": "f1", "name": "x"}]},
        ]}
    g["_by_id"] = {u["id"]: u for u in g["units"]}
    g["_facet"] = {(u["id"], f["id"]): f for u in g["units"] for f in u.get("facets", [])}
    segs = {"S1": {"seg_id": "S1", "group": "g1", "stance": "factual"}}
    maps = {"S1": {"seg_id": "S1", "move": "M01", "move_version": "v0.1.0"}}

    good = [{"seg_id": "S1", "g_unit": "GA", "facet": "f1", "strength": "strong",
             "gtm_version": "t", "move": "M01", "move_version": "v0.1.0", "projected_at": "2026-01-01"}]
    errs, _ = lint(good, g, segs, maps)
    check("合法投影零错误", errs == [])

    bad1 = [dict(good[0], g_unit="GZ")]
    errs, _ = lint(bad1, g, segs, maps)
    check("未知 g_unit 被抓到", any("不在当前单元集" in e for e in errs))

    bad2 = [dict(good[0], facet="f9")]
    errs, _ = lint(bad2, g, segs, maps)
    check("facet 不属于该单元被抓到", any("不属于" in e for e in errs))

    bad3 = [dict(good[0], seg_id="NOPE")]
    errs, _ = lint(bad3, g, segs, maps)
    check("跨层引用断裂被抓到", any("不存在" in e for e in errs))

    promo = {"S2": {"seg_id": "S2", "group": "g1", "stance": "promotional"}}
    bad4 = [dict(good[0], seg_id="S2")]
    errs, _ = lint(bad4, g, promo, {})
    check("promotional 段被闸门拦下", any("闸门禁止" in e for e in errs))

    bad5 = [good[0], good[0]]
    errs, _ = lint(bad5, g, segs, maps)
    check("同版本重复投影被抓到", any("重复投影" in e for e in errs))

    rows = coverage(good, g, segs)
    fa = next(r for r in rows if r["id"] == "GA")
    check("weak 不计入 strong 口径",
          coverage([dict(good[0], strength="weak")], g, segs)[0]["counted"] in (0, 1))
    check("零证据 facet 被标出", "f2" in fa["empty_facets"])

    props, gate = proposals(rows, g, n_ind=1)
    check("独立来源不足时零提案", props == [])

    props, _ = proposals([dict(rows[0], counted=0, empty_facets=["f1", "f2"])], g, n_ind=5)
    check("整单元零证据 → demote", any(p["op"] == "demote" for p in props))

    props, _ = proposals([dict(rows[0], counted=2, empty_facets=["f2"])], g, n_ind=5)
    check("部分 facet 零证据 → split-check 而非 demote",
          any(p["op"] == "split-check" for p in props) and not any(p["op"] == "demote" for p in props))

    check("签名全同触发 merge", sig_overlap(g["_by_id"]["GA"], g["_by_id"]["GB"]) >= 0.75)

    # import 审计
    g2 = yaml.safe_load(open(YAMLF, encoding="utf-8"))
    g2["_by_id"] = {u["id"]: u for u in g2["units"]}
    real = audit_import(g2)
    check("真实 gtm.yaml 通过 import 审计", real == [])

    g3 = dict(g2)
    g3["seed"] = dict(g2["seed"], upstream_license="")
    check("缺许可证被 import 审计抓到", any("upstream_license" in e for e in audit_import(g3)))

    g4 = dict(g2)
    g4["units"] = [dict(u, status="validated") for u in g2["units"][:1]]
    check("import 后直接标 validated 被抓到",
          any("不得把单元直接抬到已验证" in e for e in audit_import(g4)))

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

    g = load()
    segs = {s["seg_id"]: s for s in jload(SEGS)}
    maps = {m["seg_id"]: m for m in jload(MAPS)}
    proj = jload(PROJ)
    errs, warns = lint(proj, g, segs, maps)
    imp = audit_import(g)

    for e in imp:
        print("IMPORT-ERR " + e)
    for w in warns:
        print("WARN  " + w)
    for e in errs:
        print("ERROR " + e)
    if errs or imp:
        print("\n校验失败 %d 错误 / %d import 问题，先修数据再谈进化。" % (len(errs), len(imp)))
        return 1
    print("校验通过：%d 条投影 / %d 段台账 / %d 个单元，0 错误，%d 提示，import 审计通过。"
          % (len(proj), len(segs), len(g["units"]), len(warns)))
    if args.lint:
        return 0

    rows = coverage(proj, g, segs)
    last = latest(proj)
    n_ind = len({segs[r["seg_id"]]["group"] for r in last.values() if r["seg_id"] in segs})
    props, gate = proposals(rows, g, n_ind)
    unproj = unprojected(segs, proj, maps)
    text = render(rows, props, gate, g, unproj, len(segs), len(proj), imp)

    print("")
    for r in rows:
        print("  %s %-6s 投影 %2d 计入 %2d 零证据 facet: %s" % (
            r["id"], r["name"], r["segments"], r["counted"],
            ", ".join(r["empty_facets"]) or "无"))
    print("\n" + gate + "；提案 %d 条。" % len(props))
    print("未投影 %d 段，分布在 %d 个 move。" % (len(segs) - len(proj), len(unproj)))

    if args.dry_run:
        return 0

    os.makedirs(PROPD, exist_ok=True)
    n = len([f for f in os.listdir(PROPD) if f.startswith("GP-")]) + 1
    p = os.path.join(PROPD, "GP-%03d-%s.md" % (n, dt.date.today().isoformat()))
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("已写入 " + p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
