# Embodied AI Pulse 2026

> An interactive, zero-build GitHub Pages research observatory tracking **VLA**, **World Action Models (WAM)**, **JEPA**, **Robot-Use Agents (RUA)**, and **Physical Intelligence ($\pi$)** through regime shifts, citation momentum, cross-paradigm diffusion, and institutional asymmetry.

Designed with an insight-first editorial hierarchy inspired by [Top 10 in Robot Learning 2026](https://jiafei1224.github.io/top10robotlearning2026.github.io/) and synthesis methodology from [NVIDIA SRL's State of VLA/WAM at ICLR 2027](https://research.nvidia.com/labs/srl/projects/vla-iclr-2027). Defaults to **English** with an instant top-bar **English / Chinese (`EN / ZH`)** toggle and Dark/Light themes.

---

## Six Key Empirical Findings (`2026-12-17` Snapshot)

1. **VLA Share Compression (`87.9% -> 45.1%`)**: Although VLA still leads absolute volume (`1,021` papers in `2026-Q4`), its incremental share across the four embodied paradigms nearly halved within one year as **WAM (`20.0%`)** and **RUA (`20.7%`)** surged.
2. **Citation Re-Acceleration (`I-JEPA 4.3x`)**: Core foundations are accelerating rather than aging—`I-JEPA` (2023) surged from `34.2/mo` in 2025 to `146.9/mo` in 2026, `V-JEPA 2` runs at `135.5/mo`, `OpenVLA` at `404.1/mo`, and Physical Intelligence grew from `2` to `926` monthly unique citing works (`~963` projected for Dec 2026).
3. **JEPA Identity Flip (`+33.4 pp` Robotics)**: Across JEPA literature, *Robotics & Action* (`+33.4 pp`) and *World Models* (`+29.8 pp`) replaced *ImageNet / Linear Probe* (`-21.5 pp`). `86.1%` of `jepa.wiki` incoming citations originate outside Meta/NYU, and *Reinforcement Learning in Robotics* (`17.9%`) is now I-JEPA's largest citing discipline globally.
4. **Cross-Paradigm Spillover (`36.4%` WAM Penetration & `+79.3%` Cohort Mean)**: Over one-third of 2026 WAM papers (`34.2%` external) cite JEPA, accompanied by `+79.3%` mean citations and `+96.8%` FWCI (with an explicit caveat that medians remain `2.0` due to frontier-team head concentration).
5. **Regional Asymmetry (`393 vs 100`)**: US/European labs lead original JEPA creation (`255` US authors) and RUA per-paper impact (`NVIDIA 173.5`, `Stanford 139`, `CMU 125`), while China + HK + Singapore drive `393` embodied JEPA adoptions vs `100` indexed US institutional papers.
6. **Compute-Horizon Frontier & The `99.1%` Gap**: Agentic RUA baselines (`AMP1 85.6%`, `GPT-6 Astra 74.8%`) outperform VLA (`49.2%`) on RoboLab-120 at `0.15–0.22 Hz` slow-thinking speeds, yet only `1` of `660` RUA papers (`HandoffSelect`) integrates JEPA latent rollout pre-evaluation.

---

## Interactive Architecture

- **Chapter 1 — Executive Theses (`#theses`)**: 4 analytical delta KPIs + 6 clickable counter-intuitive theses linking directly to their proving visualizers.
- **Chapter 2 — Regime-Shift Lab (`#inflection`)**: 100% quarterly market-share area, `2025.01–2026.12` log/linear monthly trajectories with milestone pins and December `17/31`-day run-rate projections, and QoQ net additions.
- **Chapter 3 — Citation Momentum & Maturity (`#momentum`)**: Multi-year annual citation run-rate acceleration (`2023–2026`), age-normalized 2026 Cohort Rockets (`pi_1` lag blindspot callout), PI monthly citing curve (`2 -> 926`, cum. `6,120`) + Top-6 stack (`3,462` in 26Q4), and Concentration Spectrum (`97.3% -> 27.5%`).
- **Chapter 4 — JEPA Deep Penetration Lab (`#jepa-deep`)**: Half-year penetration slopes (`24H1–26H2`), controlled 2025/2026 A/B premium bars, keyword shift & 7-subdomain evolution, and an 8-row core diffusion heatmap matrix (`V-JEPA 2: 254` embodied, `VLA-JEPA: 5.0x` outward ratio).
- **Chapter 5 — Institutional Asymmetry & Frontier (`#asymmetry`)**: RUA institution Volume-vs-Cites/Paper quadrant, Creator-vs-Adopter geographic scissors, Zero-Shot Success vs Log-Hz frontier chart + PI `8s -> 413s` autonomy leap, and 8 filterable frontier synthesis cards.
- **Chapter 6 — Supporting Evidence Explorer (`#explorer`)**: Cleaned `5,025`-paper scatter plot (`OpenVLA`, `GR00T N1`, `LIBERO`, and `FoundationPose` purged from RUA false positives), cohort-aware Top 10 leaderboard, full search/CSV table, and 8 English 240-DPI PNG figures with lightbox viewer.

---

## Repository Structure

```text
eai-pulse-site/
├── .github/workflows/deploy-pages.yml  # Schema validation + GitHub Pages deploy
├── .gitignore
├── .nojekyll
├── AGENTS.md                           # Contract for coding agents maintaining this site
├── LICENSE                             # MIT License
├── README.md                           # Project documentation (100% English)
├── index.html                          # Single-page observatory (EN default, ZH toggle)
├── assets/
│   ├── charts/fig01..fig08_*.png       # 8 English 240-DPI publication PNGs
│   ├── css/style.css                   # Dark/Light responsive tokens & layout
│   └── js/
│       ├── i18n.js                     # EN/ZH dictionary & runtime DOM localization
│       ├── charts.js                   # Macro, Momentum, PI & Scatter SVG renderers
│       ├── charts_labs.js              # JEPA, Institution Quadrant & Frontier SVGs
│       └── app.js                      # Application state, filtering, modals & binding
├── data/
│   ├── manual_curated.json             # Bilingual curated milestones & overrides
│   ├── insights.json                   # Bilingual editorial opinion cards
│   ├── reports.json                    # Bilingual research archive & 8-chart manifest
│   ├── papers.json                     # 5,025 cleaned deduplicated paper records
│   ├── trends.json                     # Precomputed bilingual series & statistics
│   ├── meta.json                       # Snapshot counts & default_lang metadata
│   └── changelog.json                  # English maintenance audit trail
├── docs/
│   └── MAINTENANCE.md                  # Daily CLI runbook for agents & contributors
└── scripts/
    ├── analytics_builder.py            # Trajectory, premium, quadrant & thesis builders
    ├── build_site_data.py              # Standalone-safe JSON compiler
    ├── render_charts.py                # Reproducible English 240-DPI chart generator
    ├── update_daily.py                 # Stdlib CLI for papers, citations & insights
    └── validate_data.py                # Schema, i18n, PNG & CJK-doc CI gate
```

---

## Local Preview & One-Click GitHub Pages Deployment

### Run Locally

```bash
cd eai-pulse-site
python -m http.server 8765
# Open http://127.0.0.1:8765/ (append ?lang=zh or click the top-bar language toggle to switch language)
```

### Deploy to GitHub Pages

1. Push the contents of `eai-pulse-site/` to a GitHub repository (`main` branch).
2. Open **Settings -> Pages -> Build and deployment** and set **Source** to **GitHub Actions**.
3. Every push triggers `.github/workflows/deploy-pages.yml`, running `python scripts/validate_data.py` before deploying to Pages.

For daily arXiv ingestion, citation refreshes, chart regeneration, and agent maintenance workflows, see [docs/MAINTENANCE.md](./docs/MAINTENANCE.md).

---

## Data Sources & Methodology Notes

- **Literature & Citation Sources**: arXiv API, OpenAlex, OpenCitations, Crossref, `jepa.wiki`, curated Awesome repositories (`Awesome-RUA`, `Awesome-WAM`, `Awesome-VLA`), NVIDIA SRL, Physical Intelligence, and MIT CSAIL.
- **Monthly & Partial-Month Discipline**: Snapshot cutoff is `2026-12-17` (`17/31` days). Monthly series overlay dashed full-month run-rate projections (`observed * 31 / 17`) to avoid artificial end-of-month dips, while 2026 cohort comparisons separate newborn velocity from multi-year leaders.
