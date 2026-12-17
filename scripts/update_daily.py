#!/usr/bin/env python3
"""
Agent-friendly CLI to keep Embodied AI Pulse up to date without touching HTML/CSS/JS.

Examples:
  python scripts/update_daily.py --add-arxiv 2612.24836 --paradigms RUA,WAM --org "Adelaide" --takeaway "AMiND writes task schemas directly into WAM KV cache."
  python scripts/update_daily.py --refresh-citations --top 40
  python scripts/update_daily.py --add-insight --title "Headline" --source "Lab" --url "https://..." --tag "paradigm" --verdict "Key Signal" --bullets "P1|P2"
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any

SITE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SITE_DIR / "data"
UA = {"User-Agent": "EAIPulseUpdater/2.1 (mailto:research-pulse@users.noreply.github.com)"}

TAG_ALIASES = {
    "paradigm": "paradigm", "范式之争": "paradigm",
    "compute": "compute", "算力与苦涩教训": "compute",
    "benchmarks": "benchmarks", "基准与评测": "benchmarks",
    "ecosystem": "ecosystem", "开源生态": "ecosystem",
    "outlook": "outlook", "2027–2028 预测": "outlook",
}


def fetch_json(url: str, timeout: int = 15) -> dict[str, Any]:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_arxiv_meta(arxiv_id: str) -> dict[str, Any]:
    url = f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(arxiv_id)}"
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as resp:
        xml_txt = resp.read().decode("utf-8", errors="replace")
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    entry = ET.fromstring(xml_txt).find("atom:entry", ns)
    if entry is None:
        raise ValueError(f"No arXiv entry found for {arxiv_id}")
    return {
        "title": re.sub(r"\s+", " ", (entry.findtext("atom:title", "", ns) or "")).strip(),
        "date": (entry.findtext("atom:published", "", ns) or "")[:10],
        "summary": re.sub(r"\s+", " ", (entry.findtext("atom:summary", "", ns) or "")).strip(),
    }


def fetch_openalex_cites(arxiv_id: str) -> int | None:
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/10.48550/arXiv.{arxiv_id}", timeout=12)
        return int(data.get("cited_by_count", 0))
    except Exception:
        return None


def append_changelog(action: str, summary: str) -> None:
    cl_path = DATA_DIR / "changelog.json"
    entries = json.loads(cl_path.read_text(encoding="utf-8")) if cl_path.exists() else []
    entries.insert(0, {"date": datetime.now().strftime("%Y-%m-%d %H:%M"), "action": action, "summary": summary})
    cl_path.write_text(json.dumps(entries[:50], ensure_ascii=False, indent=2), encoding="utf-8")


def run_build_and_validate() -> None:
    subprocess.run([sys.executable, str(SITE_DIR / "scripts/build_site_data.py")], check=True)
    subprocess.run([sys.executable, str(SITE_DIR / "scripts/validate_data.py")], check=True)


def cmd_add_arxiv(args: argparse.Namespace) -> None:
    aid = args.add_arxiv.strip()
    curated_path = DATA_DIR / "manual_curated.json"
    curated = json.loads(curated_path.read_text(encoding="utf-8"))
    meta = {"title": args.title or "", "date": args.date or "", "summary": ""}
    if not meta["title"] or not meta["date"]:
        try:
            fetched = fetch_arxiv_meta(aid)
            meta["title"] = meta["title"] or fetched["title"]
            meta["date"] = meta["date"] or fetched["date"]
            meta["summary"] = fetched["summary"]
        except Exception as e:
            print(f"Warning: arXiv fetch failed ({e}); using CLI args only.")

    cites = fetch_openalex_cites(aid)
    if cites is None:
        cites = args.citations if args.citations is not None else 0

    entry = {
        "id": aid, "title": meta["title"] or f"arXiv:{aid}",
        "date": meta["date"] or datetime.now().strftime("%Y-%m-%d"),
        "venue": args.venue or "arXiv", "org": args.org or "", "country": args.country or "",
        "paradigms": [p.strip() for p in args.paradigms.split(",") if p.strip()],
        "citations": cites, "stars": args.stars or 0, "github": args.github or "",
        "cites_jepa": bool(args.cites_jepa),
        "takeaway": args.takeaway or (meta["summary"][:160] + "..." if meta["summary"] else ""),
        "takeaway_zh": args.takeaway_zh or "",
        "url": f"https://arxiv.org/abs/{aid}", "featured": True,
    }
    papers = curated.get("papers", [])
    idx = next((i for i, p in enumerate(papers) if p.get("id") == aid), None)
    if idx is not None:
        papers[idx] = {**papers[idx], **{k: v for k, v in entry.items() if v not in ("", None)}}
    else:
        papers.insert(0, entry)
    curated["papers"] = papers
    curated_path.write_text(json.dumps(curated, ensure_ascii=False, indent=2), encoding="utf-8")

    append_changelog("add_arxiv", f"{'Updated' if idx is not None else 'Added'} {aid}: {entry['title'][:70]} (cites={cites})")
    run_build_and_validate()


def cmd_refresh_citations(args: argparse.Namespace) -> None:
    curated_path = DATA_DIR / "manual_curated.json"
    curated = json.loads(curated_path.read_text(encoding="utf-8"))
    updated = 0
    for p in curated.get("papers", [])[: args.top]:
        pid = p.get("id", "")
        if not re.match(r"^\d{4}\.\d{4,5}$", pid):
            continue
        c = fetch_openalex_cites(pid)
        if c is not None and c > int(p.get("citations") or 0):
            p["citations"] = c
            updated += 1
        time.sleep(0.3)
    curated_path.write_text(json.dumps(curated, ensure_ascii=False, indent=2), encoding="utf-8")
    append_changelog("refresh_citations", f"Refreshed OpenAlex citations for top curated entries ({updated} increased).")
    run_build_and_validate()


def cmd_add_insight(args: argparse.Namespace) -> None:
    ins_path = DATA_DIR / "insights.json"
    data = json.loads(ins_path.read_text(encoding="utf-8"))
    slug = re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-")[:32] or f"insight-{int(time.time())}"
    b_en = [b.strip() for b in (args.bullets or args.summary).split("|") if b.strip()]
    b_zh = [b.strip() for b in (args.bullets_zh or "").split("|") if b.strip()]
    m_en = [m.strip() for m in (args.metrics or "").split(",") if m.strip()]
    tag_id = TAG_ALIASES.get(args.tag.strip(), "paradigm")

    new_card = {
        "id": slug, "tag_id": tag_id, "source": args.source,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "title": {"en": args.title, "zh": args.title_zh or args.title},
        "verdict": {"en": args.verdict, "zh": args.verdict_zh or args.verdict},
        "url": args.url,
        "metrics": [{"en": m, "zh": m} for m in m_en],
        "bullets": [{"en": b_en[i], "zh": b_zh[i] if i < len(b_zh) else b_en[i]} for i in range(len(b_en))],
    }
    data["insights"].insert(0, new_card)
    data["updated_at"] = datetime.now().strftime("%Y-%m-%d")
    ins_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    append_changelog("add_insight", f"Added insight card: {args.title[:70]}")
    run_build_and_validate()


def main() -> None:
    parser = argparse.ArgumentParser(description="Daily maintenance CLI for Embodied AI Pulse GitHub Pages")
    parser.add_argument("--add-arxiv", help="arXiv ID to fetch/upsert into manual_curated.json")
    parser.add_argument("--paradigms", default="VLA", help="Comma-separated paradigms: VLA,WAM,JEPA,RUA,PI")
    parser.add_argument("--title", help="Optional manual title override or English insight title")
    parser.add_argument("--title-zh", help="Optional Chinese insight title")
    parser.add_argument("--date", help="Optional date override YYYY-MM-DD")
    parser.add_argument("--venue", help="Venue string")
    parser.add_argument("--org", help="Organization name")
    parser.add_argument("--country", help="2-letter country code")
    parser.add_argument("--citations", type=int, help="Manual citation count fallback")
    parser.add_argument("--stars", type=int, help="GitHub stars count")
    parser.add_argument("--github", help="GitHub owner/repo")
    parser.add_argument("--cites-jepa", action="store_true", help="Flag if paper cites JEPA")
    parser.add_argument("--takeaway", help="One-line English editorial takeaway")
    parser.add_argument("--takeaway-zh", help="One-line Chinese editorial takeaway")

    parser.add_argument("--refresh-citations", action="store_true", help="Refresh OpenAlex citations for curated papers")
    parser.add_argument("--top", type=int, default=40, help="Number of curated entries to refresh")

    parser.add_argument("--add-insight", action="store_true", help="Append a new bilingual insight card")
    parser.add_argument("--source", default="Community Blog", help="Insight author/source")
    parser.add_argument("--url", default="#", help="Insight source URL")
    parser.add_argument("--tag", default="paradigm", help="Tag ID: paradigm, compute, benchmarks, ecosystem, outlook")
    parser.add_argument("--verdict", default="Key Signal", help="Short English verdict badge")
    parser.add_argument("--verdict-zh", help="Short Chinese verdict badge")
    parser.add_argument("--metrics", default="", help="Comma-separated metric chips")
    parser.add_argument("--summary", default="", help="Insight summary")
    parser.add_argument("--bullets", default="", help="Pipe-separated English bullets")
    parser.add_argument("--bullets-zh", default="", help="Pipe-separated Chinese bullets")

    args = parser.parse_args()
    if args.add_arxiv:
        cmd_add_arxiv(args)
    elif args.refresh_citations:
        cmd_refresh_citations(args)
    elif args.add_insight:
        if not args.title:
            parser.error("--add-insight requires --title")
        cmd_add_insight(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
