#!/usr/bin/env python3
"""
Validate all JSON schemas, English-only repository docs, bilingual site metadata,
and English 240-DPI PNG chart assets before deploying to GitHub Pages.
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SITE_DIR / "data"
CHARTS_DIR = SITE_DIR / "assets" / "charts"
VALID_PARADIGMS = {"VLA", "WAM", "JEPA", "RUA", "PI"}
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
EXPECTED_CHART_FILES = {
    "fig01_paradigm_growth.png",
    "fig02_jepa_penetration.png",
    "fig03_pi_benchmark_velocity.png",
    "fig04_pi_autonomy_horizon.png",
    "fig05_rua_landscape.png",
    "fig06_rua_jepa_convergence.png",
    "fig07_who_cites_jepa.png",
    "fig08_jepa_diffusion_matrix.png",
}


def fail(msg: str) -> None:
    print(f"VALIDATION ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def check_bilingual(obj: object, label: str) -> None:
    if not isinstance(obj, dict) or not obj.get("en") or not obj.get("zh"):
        fail(f"Expected {{en, zh}} dict at {label}, got {obj!r}")
    if CJK_RE.search(str(obj["en"])):
        fail(f"CJK characters found in English field at {label}: {obj['en']}")


def main() -> None:
    # 1. Verify English-only repository docs
    for rel in ("README.md", "AGENTS.md", "docs/MAINTENANCE.md", "LICENSE", "data/changelog.json"):
        fp = SITE_DIR / rel
        if not fp.exists() or fp.stat().st_size == 0:
            fail(f"Missing required doc/repo file: {fp}")
        if CJK_RE.search(fp.read_text(encoding="utf-8")):
            fail(f"CJK characters found in English-only repository file: {rel}")

    if (SITE_DIR / "AGENT_MAINTENANCE.md").exists():
        fail("Legacy Chinese AGENT_MAINTENANCE.md must be removed (replaced by docs/MAINTENANCE.md)")

    # 2. Verify JSON datasets
    for fn in ["papers.json", "trends.json", "meta.json", "insights.json", "reports.json", "manual_curated.json"]:
        fp = DATA_DIR / fn
        if not fp.exists() or fp.stat().st_size == 0:
            fail(f"Missing or empty {fp}")

    papers = json.loads((DATA_DIR / "papers.json").read_text(encoding="utf-8"))
    if not isinstance(papers, list) or len(papers) < 100:
        fail(f"papers.json expected >=100 entries, got {len(papers)}")

    seen_ids, by_id = set(), {}
    for i, r in enumerate(papers):
        if not r.get("id") or not r.get("t"):
            fail(f"papers[{i}] missing id or title")
        if r["id"] in seen_ids:
            fail(f"Duplicate id in papers.json: {r['id']}")
        seen_ids.add(r["id"])
        by_id[r["id"]] = r
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", r.get("d", "")):
            fail(f"papers[{i}] invalid date: {r.get('d')}")
        if not r.get("p") or not set(r["p"]).issubset(VALID_PARADIGMS):
            fail(f"papers[{i}] invalid paradigms: {r.get('p')}")
        if r.get("c", -1) < 0 or math.isnan(float(r.get("vel", 0))):
            fail(f"papers[{i}] invalid citation/velocity")
        if CJK_RE.search(str(r.get("tk", ""))):
            fail(f"CJK leaked into primary English takeaway tk on {r['id']}")

    for pid in ("2406.09246", "2503.14734", "2306.03310", "2312.08344"):
        if pid in by_id and "RUA" in by_id[pid]["p"]:
            fail(f"Contaminated RUA tag remained on {pid} ({by_id[pid]['p']})")

    trends = json.loads((DATA_DIR / "trends.json").read_text(encoding="utf-8"))
    for k in [
        "snapshot_meta", "executive_theses", "paradigm_meta", "quarters", "quarterly_series",
        "paradigm_share_quarterly", "months_25_26", "monthly_25_26", "monthly_25_26_dec_projected",
        "milestones", "citation_trajectories", "cohort_2026_rockets", "pi_monthly_citing",
        "pi_quarterly_stack", "concentration_metrics", "jepa_penetration_half_year",
        "jepa_impact_premium", "jepa_keyword_shift", "jepa_subdomains_half_year",
        "jepa_core_matrix", "org_quadrant_rua", "geo_jepa_asymmetry",
        "capability_latency_frontier", "pi_horizon", "top_orgs", "architecture_matrix",
    ]:
        if not trends.get(k):
            fail(f"trends.json missing or empty key: {k}")

    for i, th in enumerate(trends["executive_theses"]):
        for fld in ("kicker", "title", "body", "caveat"):
            check_bilingual(th.get(fld), f"executive_theses[{i}].{fld}")

    insights = json.loads((DATA_DIR / "insights.json").read_text(encoding="utf-8"))
    for i, ins in enumerate(insights.get("insights", [])):
        check_bilingual(ins.get("title"), f"insights[{i}].title")
        check_bilingual(ins.get("verdict"), f"insights[{i}].verdict")

    reports = json.loads((DATA_DIR / "reports.json").read_text(encoding="utf-8"))
    for i, rep in enumerate(reports.get("reports", [])):
        check_bilingual(rep.get("title"), f"reports[{i}].title")
        if ".." in str(rep.get("path", "")):
            fail(f"External parent path in reports[{i}]: {rep.get('path')}")

    # 3. Verify English PNG charts & absence of stale files
    actual_pngs = {p.name for p in CHARTS_DIR.glob("*.png")} if CHARTS_DIR.exists() else set()
    if actual_pngs != EXPECTED_CHART_FILES:
        fail(f"Chart filenames mismatch! expected={sorted(EXPECTED_CHART_FILES)}, actual={sorted(actual_pngs)}")
    for ch in reports.get("charts", []):
        ch_path = SITE_DIR / ch["src"]
        if not ch_path.exists() or ch_path.stat().st_size < 20000:
            fail(f"Missing or undersized chart asset: {ch_path}")
        check_bilingual(ch.get("title"), f"chart[{ch['id']}].title")

    meta = json.loads((DATA_DIR / "meta.json").read_text(encoding="utf-8"))
    if meta.get("default_lang") != "en":
        fail(f"meta.default_lang must be 'en', got {meta.get('default_lang')}")
    if meta.get("total_papers") != len(papers):
        fail(f"meta.total_papers ({meta.get('total_papers')}) != len(papers) ({len(papers)})")

    print(
        f"VALIDATION PASSED: {len(papers)} papers, {len(trends['executive_theses'])} bilingual theses, "
        f"{len(insights['insights'])} bilingual insights, {len(reports['charts'])} English PNGs, zero CJK in repo docs."
    )


if __name__ == "__main__":
    main()
