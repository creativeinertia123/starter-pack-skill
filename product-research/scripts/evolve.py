#!/usr/bin/env python3
"""evolve.py — 单元集进化提案器（只提案，不改 units.yaml）。

读 units/units.yaml（只读）+ memory/observations.jsonl（只读），
按 references/unit-signature.md 的四字段签名与四类变更阈值，
把提案写到 units/proposals/。

铁律：本脚本永不写入 units/units.yaml。版本 bump 由人（或 L3 授权）执行。

用法:
  python scripts/evolve.py             # 生成提案文件
  python scripts/evolve.py --dry-run   # 只打印，不落盘
  python scripts/evolve.py --self-test # 用内存 fixture 自检聚类逻辑
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
UNITS_PATH = ROOT / "units" / "units.yaml"
OBS_PATH = ROOT / "memory" / "observations.jsonl"
PROPOSAL_DIR = ROOT / "units" / "proposals"

TOKEN_RE = re.compile(r"[\u4e00-\u9fff]|[a-z0-9]+")
STOP = set("的与和或及以在从到为是了之其个条")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def tokens(value) -> set[str]:
    if not value:
        return set()
    return {t for t in TOKEN_RE.findall(str(value).lower()) if t not in STOP}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def signature_overlap(left: dict, right: dict) -> float:
    """0.4 × 输入重叠 + 0.6 × 输出重叠。两个 dict 都要有 input_object / output_object。"""
    return (
        0.4 * jaccard(tokens(left.get("input_object")), tokens(right.get("input_object")))
        + 0.6 * jaccard(tokens(left.get("output_object")), tokens(right.get("output_object")))
    )


def group_of(obs: dict) -> str:
    """独立产品计数用它，不用 product，见 unit-signature.md 第三节。"""
    return str(obs.get("group") or obs.get("product") or "?")


def load_observations(path: pathlib.Path) -> tuple[list[dict], list[int]]:
    if not path.exists():
        return [], []
    records, bad = [], []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            bad.append(lineno)
    return records, bad


def build(units_doc: dict, observations: list[dict]) -> list[dict]:
    policy = units_doc.get("policy") or {}
    min_indep = policy.get("min_independent_products", 3)
    th_match = policy.get("match_signature", 0.45)
    th_merge_sig = policy.get("merge_signature_overlap", 0.75)
    th_merge_prod = policy.get("merge_product_overlap", 0.60)
    th_split_out = policy.get("split_output_overlap", 0.50)
    th_demote = policy.get("demote_coverage", 0.20)

    units = units_doc.get("units") or []
    all_groups = {group_of(o) for o in observations}

    matched: dict[str, list[tuple[dict, float]]] = {u["id"]: [] for u in units}
    unmatched: list[dict] = []
    for obs in observations:
        best, best_score = None, 0.0
        for unit in units:
            score = signature_overlap(unit, obs)
            if score > best_score:
                best, best_score = unit, score
        if best is not None and best_score >= th_match:
            matched[best["id"]].append((obs, best_score))
        else:
            unmatched.append(obs)

    proposals: list[dict] = []

    clusters: dict[tuple[str, str], list[dict]] = {}
    for obs in unmatched:
        key = (
            str(obs.get("input_object", "")).strip(),
            str(obs.get("output_object", "")).strip(),
        )
        clusters.setdefault(key, []).append(obs)
    for key, items in clusters.items():
        indep = sorted({group_of(i) for i in items})
        if len(indep) >= min_indep:
            proposals.append({
                "kind": "add",
                "units": [],
                "summary": f"候选单元「{key[0]} → {key[1]}」在 {len(indep)} 家独立产品出现，无法归入现有单元",
                "evidence": {"signature": list(key), "independent_products": indep, "obs_count": len(items)},
            })

    for i, left in enumerate(units):
        for right in units[i + 1:]:
            sig = signature_overlap(left, right)
            pa = {group_of(o) for o, _ in matched[left["id"]]}
            pb = {group_of(o) for o, _ in matched[right["id"]]}
            prod = jaccard(pa, pb)
            if sig >= th_merge_sig and prod >= th_merge_prod:
                proposals.append({
                    "kind": "merge",
                    "units": [left["id"], right["id"]],
                    "summary": f"{left['id']} {left.get('name','')} 与 {right['id']} {right.get('name','')} 签名重叠 {sig:.2f}、产品集重叠 {prod:.2f}，实践中是同一处",
                    "evidence": {"signature_overlap": round(sig, 3), "product_overlap": round(prod, 3),
                                 "shared_products": sorted(pa & pb)},
                })

    for unit in units:
        buckets: dict[str, list[dict]] = {}
        for obs, _ in matched[unit["id"]]:
            buckets.setdefault(str(obs.get("output_object", "")).strip(), []).append(obs)
        qualified = {k: v for k, v in buckets.items()
                     if len({group_of(o) for o in v}) >= min_indep}
        if len(qualified) < 2:
            continue
        keys = list(qualified)
        separable = all(
            jaccard(tokens(a), tokens(b)) < th_split_out
            for idx, a in enumerate(keys) for b in keys[idx + 1:]
        )
        if separable:
            proposals.append({
                "kind": "split",
                "units": [unit["id"]],
                "summary": f"{unit['id']} {unit.get('name','')} 内部按输出对象分成 {len(keys)} 组，每组都有独立产品支撑",
                "evidence": {k: sorted({group_of(o) for o in v}) for k, v in qualified.items()},
            })

    # 样本不足不下判定：独立产品数未达阈值时，"覆盖率 0%"是没数据，不是没覆盖
    for unit in units if len(all_groups) >= min_indep else []:
        groups = {group_of(o) for o, _ in matched[unit["id"]]}
        coverage = len(groups) / len(all_groups)
        has_entry = any(o.get("independent_entry") for o, _ in matched[unit["id"]])
        if coverage < th_demote and not has_entry:
            proposals.append({
                "kind": "demote",
                "units": [unit["id"]],
                "summary": f"{unit['id']} {unit.get('name','')} 覆盖率 {coverage:.0%}（{len(groups)}/{len(all_groups)} 家），且无一家有独立入口，疑为单产品特有设计",
                "evidence": {"coverage": round(coverage, 3), "matched_groups": sorted(groups)},
            })

    return proposals


def render(units_doc: dict, observations: list[dict], proposals: list[dict], stamp: str) -> str:
    lines = [
        f"# 单元集进化提案 · {stamp}",
        "",
        f"- 框架版本：`{units_doc.get('version', '?')}`（{units_doc.get('status', '?')}）",
        f"- 观测条数：{len(observations)}",
        f"- 独立产品数：{len({group_of(o) for o in observations})}",
        f"- 提案条数：{len(proposals)}",
        "",
        "> 本文件由 `scripts/evolve.py` 生成，只提案不改 `units/units.yaml`。",
        "> 采纳后由人手动 bump 版本并记 `memory/evolution-log.md`。",
        "",
    ]
    if not proposals:
        lines += ["## 结论", "", "未达任何变更阈值，单元集保持不变。", ""]
        return "\n".join(lines)

    for idx, prop in enumerate(proposals, 1):
        lines += [
            f"## 提案 {idx} · `{prop['kind']}` · {', '.join(prop['units']) or '新单元'}",
            "",
            prop["summary"],
            "",
            "```json",
            json.dumps(prop["evidence"], ensure_ascii=False, indent=2),
            "```",
            "",
        ]
    return "\n".join(lines)


def self_test() -> int:
    doc = {
        "policy": {
            "min_independent_products": 3, "match_signature": 0.45,
            "merge_signature_overlap": 0.75, "merge_product_overlap": 0.60,
            "split_output_overlap": 0.50, "demote_coverage": 0.20,
        },
        "units": [
            {"id": "U1", "name": "询价", "input_object": "交易意图", "output_object": "订单"},
            {"id": "U2", "name": "执行", "input_object": "已确认的成交", "output_object": "成交记录"},
        ],
    }
    obs = [
        {"product": g, "group": g, "input_object": "适当性审查", "output_object": "审查结论"}
        for g in ["p1", "p2", "p3", "p4", "p5", "p6"]
    ]
    obs.append({"product": "p1", "group": "p1", "input_object": "已确认的成交", "output_object": "成交记录"})

    kinds = {p["kind"] for p in build(doc, obs)}
    checks = [
        ("add 被触发", "add" in kinds),
        ("demote 被触发", "demote" in kinds),
        ("无观测时不产生提案", build(doc, []) == []),
    ]
    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="单元集进化提案器（只提案，不改 units.yaml）")
    parser.add_argument("--dry-run", action="store_true", help="只打印，不落盘")
    parser.add_argument("--self-test", action="store_true", help="自检聚类逻辑")
    args = parser.parse_args()

    if args.self_test:
        return self_test()

    if not UNITS_PATH.exists():
        print(f"[evolve] 缺少 {UNITS_PATH}", file=sys.stderr)
        return 2

    units_doc = yaml.safe_load(UNITS_PATH.read_text(encoding="utf-8"))
    observations, bad = load_observations(OBS_PATH)
    if bad:
        print(f"[evolve] 跳过无法解析的观测行：{bad}", file=sys.stderr)

    proposals = build(units_doc, observations)
    stamp = datetime.date.today().isoformat()
    text = render(units_doc, observations, proposals, stamp)

    if args.dry_run:
        print(text)
        return 0

    PROPOSAL_DIR.mkdir(parents=True, exist_ok=True)
    seq = len(list(PROPOSAL_DIR.glob("P-*.md"))) + 1
    target = PROPOSAL_DIR / f"P-{seq:03d}-{stamp}.md"
    target.write_text(text, encoding="utf-8")
    print(f"[evolve] 观测 {len(observations)} 条 / 独立产品 {len({group_of(o) for o in observations})} 家"
          f" → 提案 {len(proposals)} 条 → {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
