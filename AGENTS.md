# AGENTS.md — Coding Agent Operating Contract

> Every coding agent (`Claude Code`, `Codex`, `Antigravity`, `Cursor`) maintaining this repository MUST read this file and [docs/MAINTENANCE.md](./docs/MAINTENANCE.md) before editing.

## Core Architecture Rules

1. **Strict Data / View Separation**:
   - Do **not** modify `index.html`, `assets/css/style.css`, or `assets/js/{i18n,charts,charts_labs,app}.js` for routine paper additions, citation refreshes, or editorial insight updates.
   - All content updates go strictly through the curated JSON inputs:
     - Milestone papers, RUA/JEPA tags, and bilingual takeaways: `data/manual_curated.json`
     - Frontier blog viewpoints and predictions: `data/insights.json`
     - Deep-dive report summaries and PNG manifest: `data/reports.json`
2. **English-First Repository & Bilingual Schema (`en` Default + `zh` Switch)**:
   - All documentation files (`README.md`, `AGENTS.md`, `docs/MAINTENANCE.md`), filenames, scripts, commit notes, and `data/changelog.json` entries MUST be written in **100% English** (zero CJK characters).
   - Generated site charts (`assets/charts/fig01..fig08_*.png` via `scripts/render_charts.py`) MUST remain in **100% English**.
   - Curated entries in `manual_curated.json`, `insights.json`, and `reports.json` use English as the primary field or `{ "en": "...", "zh": "..." }` objects so English mode never leaks untranslated text while Chinese mode stays complete.
3. **Mandatory Build & Validation Sequence**:
   Whenever data files change, run in order:
   ```bash
   python scripts/build_site_data.py
   python scripts/render_charts.py
   python scripts/validate_data.py
   ```
   GitHub Actions (`.github/workflows/deploy-pages.yml`) runs `python scripts/validate_data.py` on every push to `main` and rejects builds with invalid schemas, missing PNG assets, RUA contamination, or CJK characters in repository docs.
4. **Standalone Repository Preservation**:
   - `scripts/build_site_data.py` works whether or not the sibling research archive directory exists locally: when sibling CSVs/JSONs are absent, it preserves historical trajectories, concentration metrics, and institutional matrices from `data/trends.json` while recomputing `papers.json`, quarterly shares, 2026 rockets, and executive theses cleanly.
5. **Code Quality**:
   - Standard-library Python (`3.10+`) for `build_site_data.py`, `analytics_builder.py`, `update_daily.py`, and `validate_data.py`; `matplotlib` + `numpy` only for `scripts/render_charts.py`.
   - Keep every source file concise and `<= 650` lines.
