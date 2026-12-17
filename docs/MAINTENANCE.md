# Maintenance Runbook (`docs/MAINTENANCE.md`)

> Fast CLI and verification guide for maintainers and AI coding agents. Data builds and validation scripts use **Python 3.10+ standard library only** (`scripts/render_charts.py` uses `matplotlib` and `numpy` when regenerating static PNG charts).

---

## 1. Quick Daily CLI (`scripts/update_daily.py`)

### Add or Upsert an arXiv Paper

Fetches title, submission date, and abstract from the arXiv API, queries OpenAlex for live citations, updates `data/manual_curated.json`, rebuilds `papers.json` / `trends.json` / `meta.json`, logs the action to `data/changelog.json`, and runs `scripts/validate_data.py`:

```bash
python scripts/update_daily.py \
  --add-arxiv 2612.24836 \
  --paradigms RUA,WAM \
  --org "Adelaide" \
  --cites-jepa \
  --takeaway "AMiND writes structured task schemas and keyframe tokens into WAM KV caches." \
  --takeaway-zh "<Chinese one-sentence takeaway translation>"
```

- Allowed `--paradigms` (comma-separated): `VLA`, `WAM`, `JEPA`, `RUA`, `PI`.
- Optional metadata flags: `--github "owner/repo"`, `--stars 500`, `--venue "ICLR 2027"`, `--country "AU"`, `--citations 12`.

### Refresh OpenAlex Citations for Top Curated Milestones

Politely polls OpenAlex (`0.3s` spacing, zero API key required), updates `data/manual_curated.json` monotonically, recomputes age-normalized velocity and `cohort_2026_rockets`, and validates schemas:

```bash
python scripts/update_daily.py --refresh-citations --top 50
```

### Append a New Bilingual Insight Card

```bash
python scripts/update_daily.py \
  --add-insight \
  --title "English Headline" \
  --title-zh "<Chinese insight headline>" \
  --source "Author / Lab" \
  --url "https://..." \
  --tag "paradigm" \
  --verdict "Key Signal" \
  --verdict-zh "<Chinese one-sentence verdict>" \
  --metrics "Metric A,Metric B" \
  --bullets "Point 1|Point 2|Point 3" \
  --bullets-zh "<Chinese bullet 1>|<Chinese bullet 2>|<Chinese bullet 3>"
```

- Supported `--tag` IDs: `paradigm`, `compute`, `benchmarks`, `ecosystem`, `outlook` (Chinese aliases are mapped automatically).

---

## 2. Full Rebuild, Static English Charts & CI Checks

After batch-editing JSON files manually, run the complete pipeline:

```bash
python scripts/build_site_data.py
python scripts/render_charts.py
python scripts/validate_data.py
```

What `validate_data.py` checks before every GitHub Pages deploy:
- All JSON files exist, are non-empty, contain zero duplicate IDs, valid ISO dates, and clean paradigm sets (`OpenVLA`, `GR00T N1`, `LIBERO`, and `FoundationPose` cannot carry false `RUA` tags).
- `README.md`, `AGENTS.md`, and `docs/MAINTENANCE.md` exist and contain **zero CJK characters**.
- All 8 English PNG figures (`assets/charts/fig01_*.png` through `assets/charts/fig08_*.png`) exist (`>= 20 KB`), with no stale legacy chart filenames.
- `data/meta.json` specifies `"default_lang": "en"` and exact paper counts.

---

## 3. Standalone GitHub Deployment Guarantee

All frontend URLs are strictly relative (`./data/...`, `./assets/...`), compatible with both custom domains and repository subpaths (`https://<user>.github.io/<repo>/`). No external sibling folder paths (`../`) remain in `index.html` or `data/reports.json`. When running `scripts/build_site_data.py` inside a standalone GitHub clone, historical cross-year and institutional datasets inside `data/trends.json` are preserved automatically.

---

## 4. Local Preview

```bash
python -m http.server 8765
# Open http://127.0.0.1:8765/ (default English) or http://127.0.0.1:8765/?lang=zh
```
