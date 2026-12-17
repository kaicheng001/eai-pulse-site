#!/usr/bin/env python3
"""
Build compact, EN-first bilingual JSON datasets (papers.json, trends.json, meta.json)
for the Embodied AI Pulse GitHub Pages observatory.

Reads sibling research data in ../eai_research_trending/ (when available) plus
data/manual_curated.json, data/insights.json, and data/reports.json.
Standard library only — zero third-party dependencies.
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

from analytics_builder import (
    build_citation_trajectories,
    build_concentration_metrics,
    build_jepa_deep_blocks,
    build_org_and_geo_blocks,
    build_pi_and_frontier_blocks,
    build_theses_and_meta,
)

SITE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SITE_DIR / "data"
HUB_DIR = SITE_DIR.parent / "eai_research_trending"

REF_DATE = datetime(2026, 12, 17)
DEC_OBSERVED_DAYS = 17
DEC_TOTAL_DAYS = 31

# General VLA models & manipulation benchmarks that leaked into broad RUA auxiliary citation lists
RUA_NON_AGENT_EXCLUDE = {"2406.09246", "2503.14734", "2306.03310", "2312.08344"}

STRICT_RUA_CURATED = {
    "2610.02459", "2611.09892", "2611.18562", "2612.06021",
    "2612.05107", "2603.22435", "2607.00272", "2607.08448",
    "2609.24170", "2609.10522", "2609.12541", "2611.01560",
}


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def clean_date(d: str, aid: str = "") -> str:
    d = (d or "").strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", d):
        return d
    if re.match(r"^\d{4}-\d{2}$", d):
        return f"{d}-01"
    if re.match(r"^\d{4}$", d):
        return f"{d}-01-01"
    if aid and re.match(r"^[12]\d{3}\.\d{4,5}$", aid):
        return f"20{aid[:2]}-{aid[2:4]}-01"
    return "2026-01-01"


def calc_age_months(date_str: str) -> float:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", date_str or "")
    if not m:
        return 1.0
    try:
        dt = datetime(int(m.group(1)), int(m.group(2)), min(int(m.group(3)), 28))
    except ValueError:
        return 1.0
    days = max((REF_DATE - dt).days, 12)
    return max(days / 30.4375, 0.4)


def norm_org_str(raw: str) -> str:
    if not raw:
        return ""
    alias = {
        "Tsinghua University": "Tsinghua", "Shanghai Jiao Tong University": "SJTU",
        "Peking University": "PKU", "University of California, Berkeley": "UC Berkeley",
        "Stanford University": "Stanford", "Massachusetts Institute of Technology": "MIT",
        "Carnegie Mellon University": "CMU", "National University of Singapore": "NUS",
        "Nanyang Technological University": "NTU", "Zhejiang University": "ZJU",
        "Fudan University": "Fudan", "The Chinese University of Hong Kong": "CUHK",
        "Chinese University of Hong Kong": "CUHK", "The University of Hong Kong": "HKU",
        "University of Hong Kong": "HKU", "Hong Kong University of Science and Technology": "HKUST",
        "Hong Kong University of Science and Technology (Guangzhou)": "HKUST(GZ)",
        "The Hong Kong University of Science and Technology (Guangzhou)": "HKUST(GZ)",
        "University of Science and Technology of China": "USTC",
        "Institute of Automation, Chinese Academy of Sciences": "CASIA",
        "Chinese Academy of Sciences": "CAS", "Shanghai AI Laboratory": "Shanghai AI Lab",
        "Shanghai Artificial Intelligence Laboratory": "Shanghai AI Lab",
        "New York University": "NYU", "Google DeepMind": "DeepMind",
        "Meta FAIR": "Meta FAIR", "Meta AI": "Meta FAIR", "Meta": "Meta FAIR",
        "NVIDIA Research": "NVIDIA", "Nvidia (United States)": "NVIDIA",
        "Physical Intelligence": "Physical Intelligence",
    }
    out, seen = [], set()
    for p in (x.strip() for x in re.split(r"[;|,]", raw) if x.strip()):
        np = alias.get(p, p)
        if np.lower() not in seen:
            seen.add(np.lower())
            out.append(np)
    return ", ".join(out[:2])


def load_json_if_exists(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def load_base_records() -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    eai_csv = HUB_DIR / "04_eai_four_paradigms/data/paper_catalog.csv"
    rua_csv = HUB_DIR / "02_rua_and_jepa/data/rua_papers_all.csv"
    jepa_csv = HUB_DIR / "03_jepa_landscape/data/jepa_arxiv_clean.csv"

    # Fallback when sibling research directory is absent (standalone GitHub clone)
    if not eai_csv.exists() and (DATA_DIR / "papers.json").exists():
        for row in json.loads((DATA_DIR / "papers.json").read_text(encoding="utf-8")):
            p_tags = [t for t in row.get("p", []) if not (row["id"] in RUA_NON_AGENT_EXCLUDE and t == "RUA")]
            if not p_tags:
                continue
            records[row["id"]] = {
                "id": row["id"], "t": row["t"], "d": row["d"], "v": row.get("v", "arXiv"), "p": p_tags,
                "c": int(row.get("c", 0)), "vel": float(row.get("vel", 0.0)), "s": int(row.get("s", 0)),
                "g": row.get("g", ""), "o": norm_org_str(row.get("o", "")), "co": row.get("co", ""),
                "j": bool(row.get("j", False)), "js": row.get("js", ""), "tk": row.get("tk", ""),
                "tk_zh": row.get("tk_zh", ""), "u": row.get("u", ""), "f": bool(row.get("f", False)),
                "rs": bool(row.get("rs", row["id"] in STRICT_RUA_CURATED)),
            }
        return records

    if eai_csv.exists():
        with eai_csv.open("r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                aid = (row.get("arxiv_id") or "").strip()
                if not aid:
                    continue
                is_strict = row.get("is_rua_strict") == "True" or aid in STRICT_RUA_CURATED
                is_rua = (row.get("is_rua_strict") == "True" or row.get("is_rua_broad") == "True") and aid not in RUA_NON_AGENT_EXCLUDE
                p_tags = [tag for flag, tag in [(row.get("is_vla") == "True", "VLA"), (row.get("is_wam") == "True", "WAM"), (row.get("is_jepa") == "True", "JEPA"), (is_rua, "RUA")] if flag]
                if not p_tags:
                    continue
                d_str = clean_date(row.get("submitted_date", ""), aid)
                cites = int(float(row.get("cited_by_count") or 0))
                vel = float(row.get("citation_velocity") or 0) or (round(cites / calc_age_months(d_str), 1) if cites > 0 else 0.0)
                records[aid] = {
                    "id": aid, "t": (row.get("title") or "").strip(), "d": d_str,
                    "v": (row.get("venue") or "arXiv").strip() or "arXiv", "p": p_tags, "c": cites,
                    "vel": round(vel, 1), "s": 0, "g": "", "o": norm_org_str(row.get("institutions") or ""),
                    "co": ((row.get("countries") or "").split(";")[0]).strip(),
                    "j": row.get("cites_any_jepa") == "True", "js": (row.get("jepa_subdomain") or "").strip(),
                    "tk": "", "tk_zh": "", "u": f"https://arxiv.org/abs/{aid}", "f": False,
                    "rs": bool(is_strict and is_rua),
                }

    title_index = {norm_title(v["t"]): k for k, v in records.items()}
    if rua_csv.exists():
        with rua_csv.open("r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                aid = (row.get("arxiv_id") or "").strip()
                if aid in RUA_NON_AGENT_EXCLUDE:
                    continue
                title = (row.get("title") or "").strip()
                key = aid if aid else f"rua-{abs(hash(norm_title(title))) % 10**8}"
                if aid and aid in records:
                    rec = records[aid]
                elif norm_title(title) in title_index:
                    rec = records[title_index[norm_title(title)]]
                else:
                    d_str = clean_date(row.get("date", ""), aid)
                    cites = int(float(row.get("openalex_citations") or 0))
                    rec = {
                        "id": key, "t": title, "d": d_str, "v": (row.get("venue") or "arXiv").strip() or "arXiv",
                        "p": ["RUA"], "c": cites, "vel": round(cites / calc_age_months(d_str), 1) if cites > 0 else 0.0,
                        "s": 0, "g": "", "o": "", "co": "", "j": False, "js": "", "tk": "", "tk_zh": "",
                        "u": (row.get("paper_url") or (f"https://arxiv.org/abs/{aid}" if aid else "")).strip(),
                        "f": False, "rs": aid in STRICT_RUA_CURATED,
                    }
                    records[key] = rec
                    title_index[norm_title(title)] = key

                if "RUA" not in rec["p"] and rec["id"] not in RUA_NON_AGENT_EXCLUDE:
                    rec["p"].append("RUA")
                if aid in STRICT_RUA_CURATED:
                    rec["rs"] = True
                rec["s"] = max(rec["s"], int(float(row.get("github_stars") or 0)))
                repo = (row.get("github_repo") or "").strip()
                if repo and not rec["g"]:
                    rec["g"] = repo
                oa_c = int(float(row.get("openalex_citations") or 0))
                if oa_c > rec["c"]:
                    rec["c"] = oa_c
                    rec["vel"] = round(oa_c / calc_age_months(rec["d"]), 1)
                inst = norm_org_str(row.get("institutions") or "")
                if inst and not rec["o"]:
                    rec["o"] = inst
                summ = re.sub(r"Details &amp; sources\s*", "", (row.get("summary") or "")).strip()
                if summ and not rec["tk"]:
                    rec["tk"] = summ[:180].rstrip() + ("..." if len(summ) > 180 else "")

    if jepa_csv.exists():
        with jepa_csv.open("r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                aid = (row.get("arxiv_id") or "").strip()
                if aid and aid in records:
                    rec = records[aid]
                    if "JEPA" not in rec["p"]:
                        rec["p"].append("JEPA")
                    if row.get("track") and not rec["js"]:
                        rec["js"] = row["track"]
                    if row.get("venue") and rec["v"] in {"", "arXiv", "ArXiv 2026"}:
                        rec["v"] = row["venue"]
                    if not rec["o"] and row.get("institutions"):
                        rec["o"] = norm_org_str(row["institutions"])

    return records


def apply_manual_curated(records: dict[str, dict[str, Any]]) -> None:
    curated = load_json_if_exists(DATA_DIR / "manual_curated.json")
    for item in curated.get("papers", []):
        pid = item["id"].strip()
        d_str = clean_date(item.get("date", ""), pid)
        existing = records.get(pid)
        if existing:
            for src_k, dst_k in [("title", "t"), ("venue", "v"), ("github", "g"), ("jepa_subdomain", "js"), ("takeaway", "tk"), ("takeaway_zh", "tk_zh"), ("url", "u"), ("country", "co")]:
                if item.get(src_k):
                    existing[dst_k] = item[src_k]
            if item.get("date"):
                existing["d"] = d_str
            if item.get("org"):
                existing["o"] = norm_org_str(item["org"])
            for pt in item.get("paradigms", []):
                if pt not in existing["p"]:
                    existing["p"].append(pt)
            if item.get("citations") is not None and int(item["citations"]) >= existing["c"]:
                existing["c"] = int(item["citations"])
            if item.get("stars"):
                existing["s"] = max(existing["s"], int(item["stars"]))
            if "cites_jepa" in item:
                existing["j"] = bool(item["cites_jepa"])
            if item.get("featured"):
                existing["f"] = True
            if pid in STRICT_RUA_CURATED:
                existing["rs"] = True
            existing["vel"] = round(existing["c"] / calc_age_months(existing["d"]), 1) if existing["c"] > 0 else 0.0
        else:
            cites = int(item.get("citations") or 0)
            records[pid] = {
                "id": pid, "t": item["title"], "d": d_str, "v": item.get("venue", "arXiv"),
                "p": list(item.get("paradigms", ["VLA"])), "c": cites,
                "vel": round(cites / calc_age_months(d_str), 1) if cites > 0 else 0.0,
                "s": int(item.get("stars") or 0), "g": item.get("github", ""),
                "o": norm_org_str(item.get("org", "")), "co": item.get("country", "US"),
                "j": bool(item.get("cites_jepa", False)), "js": item.get("jepa_subdomain", ""),
                "tk": item.get("takeaway", ""), "tk_zh": item.get("takeaway_zh", ""),
                "u": item.get("url", f"https://arxiv.org/abs/{pid}" if "." in pid else ""),
                "f": bool(item.get("featured", True)), "rs": pid in STRICT_RUA_CURATED,
            }


def build_trends(papers_list: list[dict[str, Any]]) -> dict[str, Any]:
    prev = load_json_if_exists(DATA_DIR / "trends.json")
    eai_sum = load_json_if_exists(HUB_DIR / "04_eai_four_paradigms/data/analysis_summary.json")
    jepa_sum = load_json_if_exists(HUB_DIR / "03_jepa_landscape/data/jepa_metrics_summary.json")
    rua_sum = load_json_if_exists(HUB_DIR / "02_rua_and_jepa/data/rua_summary.json")

    quarters = [f"{y}-Q{q}" for y in (2024, 2025, 2026) for q in (1, 2, 3, 4)]
    months_25_26 = [f"{y}-{m:02d}" for y in (2025, 2026) for m in range(1, 13)]
    tracks5, tracks4 = ["VLA", "WAM", "JEPA", "RUA", "PI"], ["VLA", "WAM", "JEPA", "RUA"]

    q_counts = {p: {q: 0 for q in quarters} for p in tracks5}
    m_counts = {p: {m: 0 for m in months_25_26} for p in tracks5}
    org_counts = {p: Counter() for p in ["all", *tracks5]}
    country_counts = {p: Counter() for p in ["all", *tracks5]}

    for rec in papers_list:
        d, ym = rec["d"], rec["d"][:7]
        q = f"{d[:4]}-Q{(int(d[5:7]) - 1) // 3 + 1}" if len(d) >= 7 else ""
        orgs = [o.strip() for o in rec.get("o", "").split(",") if o.strip()]
        co = rec.get("co", "").strip()
        for o in orgs:
            org_counts["all"][o] += 1
        if co:
            country_counts["all"][co] += 1
        for pt in rec["p"]:
            if pt in q_counts and q in q_counts[pt]:
                q_counts[pt][q] += 1
            if pt in m_counts and ym in m_counts[pt]:
                m_counts[pt][ym] += 1
            if pt in org_counts:
                for o in orgs:
                    org_counts[pt][o] += 1
            if pt in country_counts and co:
                country_counts[pt][co] += 1

    share_rows = []
    for qi, q in enumerate(quarters):
        c_map = {t: q_counts[t][q] for t in tracks4}
        tot = max(1, sum(c_map.values()))
        prev_q = quarters[qi - 1] if qi > 0 else None
        share_rows.append({
            "quarter": q, "total": sum(c_map.values()), "counts": c_map,
            "shares": {t: round(c_map[t] * 100.0 / tot, 1) for t in tracks4},
            "qoq_delta": {t: c_map[t] - (q_counts[t][prev_q] if prev_q else 0) for t in tracks4},
        })

    if eai_sum:
        trajectories = build_citation_trajectories(eai_sum)
        jepa_blocks = build_jepa_deep_blocks(eai_sum, jepa_sum)
        org_geo_blocks = build_org_and_geo_blocks(eai_sum, rua_sum, norm_org_str)
        conc_metrics = build_concentration_metrics(eai_sum, jepa_sum)
    else:
        trajectories = prev.get("citation_trajectories", [])
        jepa_blocks = {k: prev.get(k, {} if "half_year" in k else []) for k in ["jepa_penetration_half_year", "jepa_impact_premium", "jepa_keyword_shift", "jepa_subdomains_half_year", "jepa_core_matrix"]}
        org_geo_blocks = {k: prev.get(k, []) for k in ["org_quadrant_rua", "org_quadrant_jepa", "geo_jepa_asymmetry"]}
        conc_metrics = prev.get("concentration_metrics", [])

    rockets = sorted(
        [{"id": r["id"], "t": r["t"], "d": r["d"], "p": r["p"], "c": r["c"], "vel": r["vel"], "o": r["o"] or r["v"], "j": r["j"], "s": r["s"]} for r in papers_list if r["d"] >= "2026-01-01" and r["c"] >= 5],
        key=lambda x: (-x["vel"], -x["c"]),
    )[:14]

    static_blocks = build_pi_and_frontier_blocks()
    theses, p_meta = build_theses_and_meta(papers_list, share_rows, trajectories, jepa_blocks["jepa_impact_premium"])

    return {
        "schema_version": "2.1",
        "snapshot_meta": {"cutoff_date": "2026-12-17", "dec_observed_days": DEC_OBSERVED_DAYS, "dec_total_days": DEC_TOTAL_DAYS},
        "executive_theses": theses,
        "paradigm_meta": p_meta,
        "quarters": quarters, "quarterly_series": q_counts, "paradigm_share_quarterly": share_rows,
        "months_25_26": months_25_26, "monthly_25_26": m_counts,
        "monthly_25_26_dec_projected": {t: round(m_counts[t]["2026-12"] * DEC_TOTAL_DAYS / DEC_OBSERVED_DAYS) for t in tracks4},
        "citation_trajectories": trajectories,
        "cohort_2026_rockets": rockets,
        "citation_lag_example": {
            "id": "pi-2026-pi1", "title": "π₁ (Action-Native 8B MoT)", "date": "2026-12-16", "c": 0, "horizon": "413s (51.6×)",
            "note": {"en": "Published 1 day before cutoff (0 cites indexed), yet shifts horizon 51.6x", "zh": "发布仅 1 天尚无索引引用，但代表动作原生范式拐点"},
        },
        "concentration_metrics": conc_metrics,
        "jepa_annual_top8": eai_sum.get("annual_citation_matrix_top8", prev.get("jepa_annual_top8", {})),
        "top_orgs": {k: v.most_common(10) for k, v in org_counts.items()},
        "top_countries": {k: v.most_common(8) for k, v in country_counts.items()},
        **jepa_blocks, **org_geo_blocks, **static_blocks,
    }


def main() -> None:
    records = load_base_records()
    apply_manual_curated(records)
    papers_list = sorted(records.values(), key=lambda r: (r["c"], r["s"], r["d"]), reverse=True)
    trends = build_trends(papers_list)

    (DATA_DIR / "papers.json").write_text(json.dumps(papers_list, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (DATA_DIR / "trends.json").write_text(json.dumps(trends, ensure_ascii=False, indent=2), encoding="utf-8")

    insights_data = load_json_if_exists(DATA_DIR / "insights.json")
    reports_data = load_json_if_exists(DATA_DIR / "reports.json")
    meta = {
        "schema_version": "2.1", "default_lang": "en",
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "snapshot_date": "2026-12-17", "total_papers": len(papers_list),
        "total_theses": len(trends.get("executive_theses", [])),
        "total_insights": len(insights_data.get("insights", [])),
        "total_reports": len(reports_data.get("reports", [])),
        "total_charts": len(reports_data.get("charts", [])),
        "paradigm_counts": {k: v["count"] for k, v in trends["paradigm_meta"].items()},
    }
    (DATA_DIR / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Built site data: papers={len(papers_list)}, theses={meta['total_theses']}, size={(DATA_DIR/'papers.json').stat().st_size//1024} KB, counts={meta['paradigm_counts']}")


if __name__ == "__main__":
    main()
