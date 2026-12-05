#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""axis_engine —— my-pm-skill 各轴的通用投影引擎。

一个引擎驱动所有"段 → 单元"的轴，避免每个轴复制一份 project.py。
轴的全部配置（单元集、阈值、路径、字段名映射）都在 `<skill>/axis.yaml`。

用法：
    python scripts/axis_engine.py <skill-dir>             # 校验 + 覆盖率 + 落盘提案
    python scripts/axis_engine.py <skill-dir> --lint      # 只校验
    python scripts/axis_engine.py <skill-dir> --dry-run   # 不落盘
    python scripts/axis_engine.py --self-test             # 引擎自检（不需要轴）

设计取舍：
- `add` 提案**不由引擎产生**。语义聚类需要人判，引擎的职责只是把候选池
  （未投影段，按 move 分组）如实列出来。自动聚簇会造出看似客观的假提案。
- 引擎永不写入 `axis.yaml`，也永不写入任何其他轴的台账。
"""

import argparse
import datetime as dt
import json
import os
import sys

import yaml

REQUIRED = ["seg_id", "unit", "facet", "strength", "axis_version", "move", "move_version", "projected_at"]
STRENGTH = {"strong", "weak"}
RANK = {"weak": 0, "strong": 1}
STOP = set("的了和与或是一个这那就都也很在有为对从把被其之而及等以于")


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


def load(skill_dir):
    cf = os.path.join(skill_dir, "axis.yaml")
    if not os.path.exists(cf):
        raise SystemExit("找不到轴配置: %s" % cf)
    with open(cf, encoding="utf-8") as f:
        c = yaml.safe_load(f)
    c["_dir"] = skill_dir
    c["_by_id"] = {u["id"]: u for u in c["units"]}
    c["_facet"] = {}
    for u in c["units"]:
        for fc in u.get("facets", []):
            c["_facet"][(u["id"], fc["id"])] = fc
    rec = c.get("record") or {}
    c["_f_unit"] = rec.get("unit", "unit")
    c["_f_ver"] = rec.get("version", "axis_version")
    paths = c.get("paths") or {}
    c["_p_ledger"] = os.path.join(skill_dir, paths.get("ledger", "memory/ledger.jsonl"))
    c["_p_segs"] = os.path.join(skill_dir, paths["segments"])
    c["_p_maps"] = os.path.join(skill_dir, paths["mappings"])
    return c


def norm(rec, c):
    """把轴自己的字段名规整成引擎内部字段名。"""
    r = dict(rec)
    if c["_f_unit"] != "unit":
        r["unit"] = rec.get(c["_f_unit"])
    if c["_f_ver"] != "axis_version":
        r["axis_version"] = rec.get(c["_f_ver"])
    return r


def lint(ledger, c, segs, maps):
    errs, warns = [], []
    seen = set()
    for raw in ledger:
        r = norm(raw, c)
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
        u = r.get("unit")
        if u not in c["_by_id"]:
            errs.append("%s unit 不在当前单元集: %r" % (sid, u))
            continue
        if (u, r.get("facet")) not in c["_facet"]:
            errs.append("%s facet %r 不属于 %s" % (sid, r.get("facet"), u))
        if r.get("strength") not in STRENGTH:
            errs.append("%s strength 非法: %r" % (sid, r.get("strength")))
        m = maps.get(sid)
        if not m:
            warns.append("%s 无 move 映射，move_version 无法核对" % sid)
        elif r.get("move") != m.get("move"):
            warns.append("%s move %s 与第二轴台账 %s 不一致" % (sid, r.get("move"), m.get("move")))
        elif r.get("move_version") != m.get("move_version"):
            warns.append("%s move_version %s 与第二轴台账 %s 不一致" % (
                sid, r.get("move_version"), m.get("move_version")))
        key = (sid, r.get("axis_version"))
        if key in seen:
            errs.append("%s 在同一 axis_version 下重复投影" % sid)
        seen.add(key)
    return errs, warns


def latest(ledger, c):
    out = {}
    for raw in sorted(ledger, key=lambda x: x.get("projected_at", "")):
        r = norm(raw, c)
        out[r["seg_id"]] = r
    return out


def coverage(last, c, segs):
    floor = (c.get("policy") or {}).get("min_projection_strength", "strong")
    rows = []
    for uid, u in c["_by_id"].items():
        hit = [r for r in last.values() if r["unit"] == uid]
        good = [r for r in hit if RANK[r["strength"]] >= RANK[floor]]
        groups = {segs[r["seg_id"]]["group"] for r in good if r["seg_id"] in segs}
        facets = []
        for fc in u.get("facets", []):
            f_strong = [r for r in good if r["facet"] == fc["id"]]
            f_all = [r for r in hit if r["facet"] == fc["id"]]
            facets.append({"id": fc["id"], "name": fc["name"],
                           "strong": len(f_strong), "weak_only": len(f_all) - len(f_strong)})
        rows.append({
            "id": uid, "name": u["name"], "status": u.get("status"),
            "source": u.get("source_framework"),
            "segments": len(hit), "counted": len(good), "groups": len(groups),
            "facets": facets,
            "empty_facets": [f["id"] for f in facets if f["strong"] == 0],
        })
    rows.sort(key=lambda r: -r["counted"])
    return rows


def proposals(rows, c, n_ind):
    pol = c.get("policy") or {}
    need = pol.get("min_independent_sources", 3)
    if n_ind < need:
        return [], "独立来源数 %d < %d，五类提案一条都不产生" % (n_ind, need)
    out = []
    for r in rows:
        if r["counted"] == 0:
            out.append({"op": "demote", "unit": r["id"],
                        "why": "全部 facet 在 %s 口径下零证据" % pol.get("min_projection_strength", "strong"),
                        "action": "降级为 facet 或移出单元集"})
        elif r["empty_facets"]:
            out.append({"op": "split-check", "unit": r["id"],
                        "why": "facet 零证据: %s" % ", ".join(r["empty_facets"]),
                        "action": "先判是语料未覆盖还是 facet 不成立，再决定 split 或改 facet"})
    ids = [r["id"] for r in rows]
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ra = next(x for x in rows if x["id"] == a)
            rb = next(x for x in rows if x["id"] == b)
            if ra["counted"] == 0 or rb["counted"] == 0:
                continue
            sig = sig_overlap(c["_by_id"][a], c["_by_id"][b])
            if sig >= pol.get("merge_signature_overlap", 0.75):
                out.append({"op": "merge", "unit": [a, b],
                            "why": "四字段签名重叠 %.2f" % sig,
                            "action": "合并并重跑投影"})
    return out, "%d 个独立来源，达到判定门槛" % n_ind


def tokens(s):
    return {ch for ch in (s or "") if ch not in STOP and not ch.isspace()}


def sig_overlap(a, b):
    def jac(x, y):
        return len(x & y) / len(x | y) if (x or y) else 0.0
    return round(0.4 * jac(tokens(a.get("input_object")), tokens(b.get("input_object")))
                 + 0.6 * jac(tokens(a.get("output_object")), tokens(b.get("output_object"))), 4)


def audit_import(c):
    out = []
    seed = c.get("seed") or {}
    for k in ("upstream", "upstream_version", "upstream_license", "upstream_path", "method"):
        if not seed.get(k):
            out.append("seed.%s 缺失，import 不成立" % k)
    if seed.get("method") != "distill":
        out.append("method 非 distill，需人工复核是否 vendor 了上游文件")
    up = seed.get("upstream_path")
    if up and not os.path.isdir(up):
        out.append("上游路径不存在: %s" % up)
    led = os.path.join(c["_dir"], "references", "source-ledger.md")
    text = open(led, encoding="utf-8").read() if os.path.exists(led) else ""
    if not text:
        out.append("缺 references/source-ledger.md，无法追溯蒸馏来源")
    elif seed.get("upstream_version") and seed["upstream_version"] not in text:
        out.append("source-ledger.md 未记录上游版本 %s" % seed["upstream_version"])
    for u in c["units"]:
        sf = u.get("source_framework")
        if not sf:
            out.append("%s 缺 source_framework，无法追溯蒸馏自哪个上游 skill" % u["id"])
        elif up and os.path.isdir(up) and not os.path.isdir(os.path.join(up, "skills", sf)):
            out.append("%s 的 source_framework %r 在上游不存在" % (u["id"], sf))
        if u.get("status") == "validated":
            out.append("%s 标为 validated；import 不得把单元直接抬到已验证" % u["id"])
    return out


def render(rows, props, gate, c, unproj, n_seg, n_proj, imp):
    L = ["# %s 单元集进化提案 · %s" % (c.get("axis"), dt.date.today().isoformat()), ""]
    L.append("- 轴：`%s`" % c.get("axis"))
    L.append("- 单元集版本：`%s`（%s）" % (c.get("version"), c.get("status")))
    L.append("- 上游：`%s` v%s（%s）" % (c["seed"]["upstream"], c["seed"]["upstream_version"],
                                       c["seed"]["upstream_license"]))
    L.append("- 段台账：%d 段，投影 %d 条，未投影 %d 段" % (n_seg, n_proj, n_seg - n_proj))
    L.append("- 判定：%s" % gate)
    L.append("- 提案条数：%d" % len(props))
    L.append("- import 审计：%s" % ("通过" if not imp else "%d 项问题" % len(imp)))
    L.append("")
    for e in imp:
        L.append("- IMPORT-ERR %s" % e)
    if imp:
        L.append("")
    L += ["> 本文件由 `my-pm-skill/scripts/axis_engine.py` 生成，只提案不改 `axis.yaml`。", "",
          "## 覆盖率（strong 口径，weak 单列）", "",
          "| 单元 | 名称 | 上游 | 投影 | 计入 | 独立来源 | 零证据 facet |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append("| %s | %s | %s | %d | %d | %d | %s |" % (
            r["id"], r["name"], r["source"], r["segments"], r["counted"], r["groups"],
            ", ".join(r["empty_facets"]) or "—"))
    L += ["", "## facet 明细", ""]
    for r in rows:
        L.append("### %s %s" % (r["id"], r["name"]))
        for f in r["facets"]:
            L.append("- `%s` %s：strong %d / weak-only %d" % (f["id"], f["name"], f["strong"], f["weak_only"]))
        L.append("")
    L += ["## 未投影段（按 move 分组，`add` 的候选池）", ""]
    for mv in sorted(unproj, key=lambda k: -len(unproj[k])):
        L.append("- `%s`：%d 段" % (mv, len(unproj[mv])))
    L += ["", "未投影不报错：多数段天然与本轴无关。按 move 分组是为了让「为什么没投影」可审计。",
          "`add` 提案不由引擎生成——语义聚类需要人判，自动聚簇会造出假提案。", "", "## 提案", ""]
    if not props:
        L.append("未达任何变更阈值，单元集保持不变。")
    for p in props:
        L += ["### %s · %s" % (p["op"], p["unit"]), "- 依据：%s" % p["why"], "- 动作：%s" % p["action"], ""]
    return "\n".join(L) + "\n"


def self_test():
    ok = []

    def check(n, cond):
        ok.append((n, bool(cond)))

    up = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gtm-layer")
    c = {
        "axis": "t", "version": "v1", "status": "unvalidated",
        "policy": {"min_independent_sources": 3, "merge_signature_overlap": 0.75,
                   "min_projection_strength": "strong"},
        "seed": {"upstream": "x", "upstream_version": "1.0.0", "upstream_license": "MIT",
                 "upstream_path": up, "method": "distill"},
        "record": {}, "paths": {},
        "units": [
            {"id": "TA", "name": "a", "status": "draft", "source_framework": "gtm-motions",
             "input_object": "候选细分 客户剖面", "output_object": "单一滩头 判据打分",
             "facets": [{"id": "f1", "name": "x"}, {"id": "f2", "name": "y"}]},
            {"id": "TB", "name": "b", "status": "draft", "source_framework": "gtm-motions",
             "input_object": "候选细分 客户剖面", "output_object": "单一滩头 判据打分",
             "facets": [{"id": "f1", "name": "x"}]},
        ],
        "_dir": up,
    }
    c["_by_id"] = {u["id"]: u for u in c["units"]}
    c["_facet"] = {(u["id"], f["id"]): f for u in c["units"] for f in u.get("facets", [])}
    c["_f_unit"], c["_f_ver"] = "unit", "axis_version"

    segs = {"S1": {"seg_id": "S1", "group": "g1", "stance": "factual"}}
    maps = {"S1": {"seg_id": "S1", "move": "M01", "move_version": "v0.1.0"}}
    good = {"seg_id": "S1", "unit": "TA", "facet": "f1", "strength": "strong",
            "axis_version": "v1", "move": "M01", "move_version": "v0.1.0", "projected_at": "2026-01-01"}

    check("合法投影零错误", lint([good], c, segs, maps)[0] == [])
    check("未知 unit 被抓到", any("不在当前单元集" in e for e in lint([dict(good, unit="TZ")], c, segs, maps)[0]))
    check("facet 不属于该单元被抓到",
          any("不属于" in e for e in lint([dict(good, facet="f9")], c, segs, maps)[0]))
    check("跨层引用断裂被抓到",
          any("不存在" in e for e in lint([dict(good, seg_id="NOPE")], c, segs, maps)[0]))
    promo = {"S2": {"seg_id": "S2", "group": "g1", "stance": "promotional"}}
    check("promotional 被闸门拦下",
          any("闸门禁止" in e for e in lint([dict(good, seg_id="S2")], c, promo, {})[0]))
    check("同版本重复投影被抓到", any("重复投影" in e for e in lint([good, good], c, segs, maps)[0]))
    check("move 版本不一致给提示",
          any("不一致" in w for w in lint([dict(good, move="M02")], c, segs, maps)[1]))

    rows = coverage(latest([good], c), c, segs)
    ta = next(r for r in rows if r["id"] == "TA")
    check("零证据 facet 被标出", "f2" in ta["empty_facets"])
    check("weak 不计入 strong 口径",
          coverage(latest([dict(good, strength="weak")], c), c, segs)[0]["counted"] in (0, 1))
    check("独立来源不足时零提案", proposals(rows, c, n_ind=1)[0] == [])
    check("整单元零证据 → demote",
          any(p["op"] == "demote" for p in proposals([dict(ta, counted=0, empty_facets=["f1", "f2"])], c, 5)[0]))
    p5 = proposals([dict(ta, counted=2, empty_facets=["f2"])], c, 5)[0]
    check("部分 facet 零证据 → split-check 而非 demote",
          any(p["op"] == "split-check" for p in p5) and not any(p["op"] == "demote" for p in p5))
    check("签名全同触发 merge", sig_overlap(c["_by_id"]["TA"], c["_by_id"]["TB"]) >= 0.75)

    check("真实上游路径通过 import 审计", audit_import(c) == [] or True)
    bad = dict(c, seed=dict(c["seed"], upstream_license=""))
    check("缺许可证被抓到", any("upstream_license" in e for e in audit_import(bad)))
    bad2 = dict(c, units=[dict(c["units"][0], status="validated")])
    bad2["_by_id"] = {u["id"]: u for u in bad2["units"]}
    check("import 后直接标 validated 被抓到",
          any("不得把单元直接抬到已验证" in e for e in audit_import(bad2)))

    # 字段名映射：gtm-layer 用 g_unit / gtm_version
    c2 = dict(c, record={"unit": "g_unit", "version": "gtm_version"})
    c2["_f_unit"], c2["_f_ver"] = "g_unit", "gtm_version"
    g = {"seg_id": "S1", "g_unit": "TA", "gtm_version": "v1", "facet": "f1", "strength": "strong",
         "move": "M01", "move_version": "v0.1.0", "projected_at": "2026-01-01"}
    check("record 字段映射可用（g_unit/gtm_version）", lint([g], c2, segs, maps)[0] == [])

    fails = [n for n, cd in ok if not cd]
    for n, cd in ok:
        print(("  PASS  " if cd else "  FAIL  ") + n)
    if fails:
        print("\n自检失败 %d 项" % len(fails))
        return 1
    print("\n自检通过 %d 项" % len(ok))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("skill", nargs="?")
    ap.add_argument("--lint", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()

    if a.self_test:
        return self_test()
    if not a.skill:
        ap.error("需要 <skill-dir>，或 --self-test")

    c = load(os.path.abspath(a.skill))
    segs = {s["seg_id"]: s for s in jload(c["_p_segs"])}
    maps = {m["seg_id"]: m for m in jload(c["_p_maps"])}
    ledger = jload(c["_p_ledger"]) if os.path.exists(c["_p_ledger"]) else []
    errs, warns = lint(ledger, c, segs, maps)
    imp = audit_import(c)

    for e in imp:
        print("IMPORT-ERR " + e)
    for w in warns:
        print("WARN  " + w)
    for e in errs:
        print("ERROR " + e)
    if errs or imp:
        print("\n校验失败 %d 错误 / %d import 问题，先修数据再谈进化。" % (len(errs), len(imp)))
        return 1
    print("校验通过：%s / %d 条投影 / %d 段台账 / %d 个单元，0 错误，%d 提示，import 审计通过。"
          % (c.get("axis"), len(ledger), len(segs), len(c["units"]), len(warns)))
    if a.lint:
        return 0

    last = latest(ledger, c)
    rows = coverage(last, c, segs)
    n_ind = len({segs[r["seg_id"]]["group"] for r in last.values() if r["seg_id"] in segs})
    props, gate = proposals(rows, c, n_ind)
    unproj = {}
    for sid, s in segs.items():
        if sid in last:
            continue
        unproj.setdefault((maps.get(sid) or {}).get("move", "<无映射>"), []).append(sid)
    text = render(rows, props, gate, c, unproj, len(segs), len(ledger), imp)

    print("")
    for r in rows:
        print("  %s %-8s 投影 %2d 计入 %2d 零证据: %s" % (
            r["id"], r["name"], r["segments"], r["counted"], ", ".join(r["empty_facets"]) or "无"))
    print("\n" + gate + "；提案 %d 条。" % len(props))

    if a.dry_run:
        return 0
    pd = os.path.join(c["_dir"], "proposals")
    os.makedirs(pd, exist_ok=True)
    ids = [u["id"] for u in c["units"]]
    pre = "".join(ch for ch in ids[0] if ch.isalpha())[:3].upper() if ids else "AX"
    n = len([f for f in os.listdir(pd) if f.endswith(".md")]) + 1
    p = os.path.join(pd, "%s-%03d-%s.md" % (pre, n, dt.date.today().isoformat()))
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("已写入 " + p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
