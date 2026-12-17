#!/usr/bin/env python3
"""
Bilingual (EN-first + ZH) analytical dataset builders for Embodied AI Pulse v2.1.
Computes citation re-acceleration, JEPA penetration/premiums, topic identity flips,
institutional/geographic asymmetry, frontier trade-offs, and executive theses.
"""

from __future__ import annotations

import re
from typing import Any, Callable


def bi(en: str, zh: str) -> dict[str, str]:
    return {"en": en, "zh": zh}


def _split_keyword_topic(raw: str) -> dict[str, str]:
    m = re.match(r"^(.*?)\s*/\s*([^\x00-\x7f].*)$", (raw or "").strip())
    if m:
        return {"en": m.group(1).strip(), "zh": m.group(2).strip()}
    if "SIGReg" in raw:
        return {"en": raw.strip(), "zh": "高斯 / SIGReg 防坍缩理论"}
    return {"en": raw.strip(), "zh": raw.strip()}


def build_citation_trajectories(eai_sum: dict[str, Any]) -> list[dict[str, Any]]:
    wanted_non_jepa = {
        "2406.09246": ("OpenVLA", "VLA"),
        "2410.24164": ("π₀", "PI"),
        "2504.16054": ("π₀.₅", "PI"),
        "2307.15818": ("RT-2", "VLA"),
        "2503.14734": ("GR00T N1", "VLA"),
        "2303.04137": ("Diffusion Policy", "VLA"),
        "2411.04983": ("DINO-WM", "WAM"),
        "2501.03575": ("NVIDIA Cosmos", "WAM"),
        "2602.15922": ("DreamZero", "WAM"),
    }
    rows: list[dict[str, Any]] = []
    for b in eai_sum.get("non_jepa_benchmarks", []):
        aid = b.get("arxiv_id", "")
        if aid not in wanted_non_jepa:
            continue
        label, ptag = wanted_non_jepa[aid]
        by_yr = {str(x["year"]): int(x["cited_by_count"]) for x in b.get("counts_by_year", [])}
        y23, y24, y25, y26 = by_yr.get("2023", 0), by_yr.get("2024", 0), by_yr.get("2025", 0), by_yr.get("2026", 0)
        m25, m26 = round(y25 / 12.0, 1), round(y26 / 11.55, 1)
        rows.append({
            "id": aid, "label": label, "paradigm": ptag,
            "pub_year": int(b.get("pub_year") or 2024),
            "total": int(b.get("cited_by_count") or 0),
            "y2023": y23, "y2024": y24, "y2025": y25, "y2026": y26,
            "m2025": m25, "m2026": m26,
            "accel_x": round(m26 / m25, 2) if y25 >= 20 else None,
        })

    jepa_pick = [
        ("I-JEPA (CVPR'23)", "I-JEPA", "2301.08243", "JEPA", 2023, 2369),
        ("V-JEPA 2 & 2-AC (arXiv'25)", "V-JEPA 2", "2506.09985", "JEPA", 2025, 1695),
        ("V-JEPA (arXiv'24)", "V-JEPA", "2404.08471", "JEPA", 2024, 1058),
        ("LeWorldModel (arXiv'26)", "LeWorldModel", "2603.19312", "JEPA", 2026, 554),
    ]
    ann = eai_sum.get("annual_citation_matrix_top8", {})
    for src_key, label, aid, ptag, pyr, tot in jepa_pick:
        by_yr = ann.get(src_key, {})
        y23, y24, y25, y26 = int(by_yr.get("2023", 0)), int(by_yr.get("2024", 0)), int(by_yr.get("2025", 0)), int(by_yr.get("2026", 0))
        m25, m26 = round(y25 / 12.0, 1), round(y26 / 11.55, 1)
        rows.append({
            "id": aid, "label": label, "paradigm": ptag, "pub_year": pyr, "total": tot,
            "y2023": y23, "y2024": y24, "y2025": y25, "y2026": y26,
            "m2025": m25, "m2026": m26,
            "accel_x": round(m26 / m25, 2) if y25 >= 20 else None,
        })
    rows.sort(key=lambda r: -r["m2026"])
    return rows


def build_jepa_deep_blocks(eai_sum: dict[str, Any], jepa_sum: dict[str, Any]) -> dict[str, Any]:
    who = eai_sum.get("who_cites_jepa", {})
    pen = who.get("penetration", {})
    half_years = ["2024-H1", "2024-H2", "2025-H1", "2025-H2", "2026-H1", "2026-H2"]

    pen_hy = {"half_years": half_years, "tracks": {}}
    track_names = [
        ("WAM", bi("WAM (World Action Models)", "WAM 世界动作模型")),
        ("VLA", bi("VLA (Vision-Language-Action)", "VLA 视觉-语言-动作")),
        ("RUA_broad", bi("RUA (Broad Agentic)", "RUA Broad 广义代理")),
        ("RUA_strict", bi("RUA (Strict Coding)", "RUA Strict 严格代理")),
    ]
    for trk, lbl in track_names:
        bh = pen.get(trk, {}).get("by_half", {})
        pen_hy["tracks"][trk] = {
            "label": lbl,
            "overall_pct": pen.get(trk, {}).get("pct_all", 0.0),
            "ext_pct": pen.get(trk, {}).get("pct_external", 0.0),
            "series": [
                {"hy": hy, "pct": bh.get(hy, {}).get("pct_all", 0.0), "ext_pct": bh.get(hy, {}).get("pct_ext", 0.0), "n": bh.get(hy, {}).get("n_all", 0), "citing": bh.get(hy, {}).get("citing_all", 0)}
                for hy in half_years
            ],
        }

    prem_raw = who.get("impact_premium", {})
    premium_cards = []
    specs = [
        ("WAM", "2026", bi("WAM · 2026 Cohort", "WAM · 2026 同届"),
         bi("Identical 2.0 median: lift driven by frontier world-model teams (FWCI +96.8%)", "中位数同为 2.0：溢价主要由头部世界基础模型拉升 (FWCI +96.8%)")),
        ("VLA", "2026", bi("VLA · 2026 Cohort", "VLA · 2026 同届"),
         bi("Frontier VLAs adding latent foresight pull ahead in mean cites (FWCI +40.2%)", "头部引入潜世界预训练者拉高均值与 FWCI (+40.2%)")),
        ("VLA", "2025", bi("VLA · 2025 Cohort", "VLA · 2025 同届"),
         bi("Median citation shift 45.0 vs 31.0 (1.45x)—not purely fat-tail", "中位被引达 45.0 vs 31.0 (1.45×)，呈现整体分布右移")),
    ]
    for trk, yr, cohort_lbl, caveat in specs:
        blk = prem_raw.get(trk, {}).get(yr, {})
        cj, nc = blk.get("citing_jepa", {}), blk.get("not_citing_jepa", {})
        mj, mc = float(cj.get("mean") or 0), float(nc.get("mean") or 1)
        fj, fc = float(blk.get("citing_jepa_mean_fwci") or 0), float(blk.get("not_citing_jepa_mean_fwci") or 1)
        premium_cards.append({
            "cohort": cohort_lbl, "n_jepa": int(cj.get("n") or 0), "n_ctrl": int(nc.get("n") or 0),
            "mean_jepa": round(mj, 2), "mean_ctrl": round(mc, 2),
            "mean_lift_pct": round((mj / mc - 1) * 100, 1) if mc > 0 else 0.0,
            "median_jepa": float(cj.get("median") or 0), "median_ctrl": float(nc.get("median") or 0),
            "fwci_jepa": round(fj, 2), "fwci_ctrl": round(fc, 2),
            "fwci_lift_pct": round((fj / fc - 1) * 100, 1) if fc > 0 else 0.0,
            "caveat": caveat,
        })

    roles = {
        "V-JEPA 2 & 2-AC (arXiv'25)": bi("#1 cross-paradigm hub (254 embodied citations)", "跨范式第一枢纽 (254 篇具身引用)"),
        "VLA-JEPA (ECCV'26)": bi("5.0x outward embodied pull (159 vs 32 self)", "外向具身比 5.0× (159 具身 vs 32 自引)"),
        "I-JEPA (CVPR'23)": bi("Foundational origin · #1 global domain is Robotics RL", "理论源头 · 机器人 RL 为全球第一施引学科"),
        "V-JEPA (arXiv'24)": bi("Video feature-prediction backbone (61 embodied)", "视频特征预测底座 (61 篇具身引用)"),
        "V-JEPA 2.1 (ECCV'26)": bi("Dense prediction +20% grasping (WAM > VLA)", "稠密预测抓取 +20% (WAM>VLA)"),
        "LeWorldModel (arXiv'26)": bi("15M px-to-latent · 48x faster MPC planning", "15M 像素端到端 · 48× 规划提速 (WAM 主选)"),
        "LeJEPA (arXiv'25)": bi("SIGReg provable anti-collapse theory backbone", "SIGReg 理论防坍缩基石 (JEPA 内聚)"),
        "VL-JEPA (arXiv'25)": bi("Latent multimodal bridge (52 self / 9 embodied)", "嵌入态多模态桥梁 (52 自引 / 9 具身)"),
    }
    cmat = who.get("core_matrix", {})
    core_rows = []
    for k, role in roles.items():
        row = cmat.get(k)
        if not row:
            continue
        union_e, jself = int(row.get("Union_Embodied") or 0), int(row.get("JEPA_self") or 0)
        core_rows.append({
            "label": k, "vla": int(row.get("VLA") or 0), "wam": int(row.get("WAM") or 0),
            "rua": int(row.get("RUA_broad") or 0), "embodied": union_e, "jepa_self": jself,
            "ext_ratio": round(union_e / max(1, jself), 2), "role": role,
        })

    kw_rows = [{**r, "topic_bi": _split_keyword_topic(r.get("topic", ""))} for r in jepa_sum.get("keyword_shift", [])]

    return {
        "jepa_penetration_half_year": pen_hy,
        "jepa_impact_premium": premium_cards,
        "jepa_keyword_shift": kw_rows,
        "jepa_subdomains_half_year": eai_sum.get("jepa_subdomains", {}).get("by_half_year", {}),
        "jepa_core_matrix": core_rows,
    }


def build_org_and_geo_blocks(
    eai_sum: dict[str, Any], rua_sum: dict[str, Any], norm_org: Callable[[str], str]
) -> dict[str, Any]:
    region_us = {"CMU", "NVIDIA", "UC Berkeley", "Stanford University", "MIT", "Northwestern University", "Princeton University", "UIUC", "USC"}
    org_rua = []
    for r in rua_sum.get("top_institutions", [])[:15]:
        name = norm_org(r["institution"])
        cnt, cites = int(r["papers"]), int(r["openalex_citations"])
        org_rua.append({
            "org": name, "papers": cnt, "cites": cites, "cpp": round(cites / max(1, cnt), 1),
            "region": "US" if (name in region_us or r["institution"] in region_us) else "CN/APAC",
        })

    who = eai_sum.get("who_cites_jepa", {})
    org_jepa = []
    for r in who.get("top_citing_institutions", [])[:15]:
        cnt, cites = int(r["total"]), int(r["citing_papers_total_citations"])
        org_jepa.append({
            "org": norm_org(r["institution"]), "country": r.get("country", "CN"),
            "papers": cnt, "cites": cites, "cpp": round(cites / max(1, cnt), 1),
            "vla": int(r.get("VLA") or 0), "wam": int(r.get("WAM") or 0),
        })

    authors_map = {x["code"]: x for x in who.get("jepa_author_countries", [])}
    citers_map = {x["code"]: x for x in who.get("citing_countries", [])}
    country_zh = {"CN": "中国大陆", "US": "美国", "HK": "中国香港", "SG": "新加坡", "GB": "英国", "CA": "加拿大", "DE": "德国", "FR": "法国", "KR": "韩国"}
    geo_rows = []
    for code in ["CN", "US", "HK", "SG", "GB", "CA", "DE", "FR", "KR"]:
        a, c = authors_map.get(code, {}), citers_map.get(code, {})
        en_name = (c.get("country") or a.get("country") or code).replace(" SAR", "")
        geo_rows.append({
            "code": code, "country": bi(en_name, country_zh.get(code, en_name)),
            "creators": int(a.get("count") or 0), "embodied_citers": int(c.get("count") or 0),
        })
    return {"org_quadrant_rua": org_rua, "org_quadrant_jepa": org_jepa, "geo_jepa_asymmetry": geo_rows}


def build_concentration_metrics(eai_sum: dict[str, Any], jepa_sum: dict[str, Any]) -> list[dict[str, Any]]:
    tr, jk = eai_sum.get("tracks", {}), jepa_sum.get("kpis", {})
    specs = [
        ("RUA_strict", bi("Strict RUA (2026 Q4 Wave)", "Strict RUA (2026 Q4 萌芽)"), bi("Nascent Spike", "爆发萌芽期"), None,
         bi("Nearly all cites cluster on pioneers (OpenRUA, AMP1, PEAR)", "几乎所有引用集中在 OpenRUA / AMP1 / PEAR 等少数先行者")),
        ("JEPA_all", bi("JEPA Ecosystem (Dual Hub)", "JEPA 全生态 (双核驱动)"), bi("Hub Diffusion", "枢纽扩散期"), jk.get("citation_gini", 0.903),
         bi("Gini 0.903 driven by I-JEPA & V-JEPA 2 twin gravity wells", "基尼系数 0.903，I-JEPA 与 V-JEPA 2 构成高中心度双塔")),
        ("WAM", bi("WAM World Action Models", "WAM 世界动作模型"), bi("Hyper-Scaling", "快速扩容期"), None,
         bi("99% published in 2026; DreamZero, Cosmos 3 & V-JEPA 2 lead", "99% 产自 2026 年，DreamZero / Cosmos 3 / V-JEPA 2 领跑")),
        ("VLA", bi("VLA Vision-Language-Action", "VLA 视觉-语言-动作"), bi("Broad Maturity", "成熟普及期"), None,
         bi("Deep mid-tier tail with highest 4.0 median cites across paradigms", "腰部与长尾研究充分展开，中位被引 4.0 为四大范式最高")),
    ]
    out = []
    for tid, lbl, stage, gini, note in specs:
        bm = tr[tid]["bibliometrics"]
        row = {
            "id": tid, "label": lbl, "n": bm["n"], "mean": bm["mean"], "median": bm["median"],
            "h": bm["h_index"], "g": bm["g_index"], "top10_share": round(bm["top10_share"] * 100, 1),
            "stage": stage, "note": note,
        }
        if gini is not None:
            row["gini"] = gini
        out.append(row)
    return out


def build_pi_and_frontier_blocks() -> dict[str, Any]:
    pi_months = ["24-11", "24-12", "25-01", "25-02", "25-03", "25-04", "25-05", "25-06", "25-07", "25-08", "25-09", "25-10", "25-11", "25-12", "26-01", "26-02", "26-03", "26-04", "26-05", "26-06", "26-07", "26-08", "26-09", "26-10", "26-11", "26-12"]
    pi_exact = [2, 2, 3, 9, 15, 5, 49, 60, 23, 28, 59, 160, 100, 101, 92, 144, 225, 262, 273, 566, 374, 339, 926, 758, 763, 528]
    pi_cum, run = [], 0
    for m, v in zip(pi_months, pi_exact):
        run += (93 if m == "25-01" else 156 if m == "26-01" else 0) + v
        pi_cum.append(run)
    off = 6120 - pi_cum[-1]
    pi_cum = [c + off for c in pi_cum]

    return {
        "pi_monthly_citing": {
            "months": pi_months, "exact_counts": pi_exact, "cum_series": pi_cum, "dec_projected": 963,
            "milestones": {
                "24-11": bi("π₀ Release", "π₀ 发布"), "25-02": bi("openpi OSS", "openpi 开源"),
                "25-04": bi("π₀.₅", "π₀.₅"), "25-06": bi("RTC / KI", "RTC / KI"),
                "25-11": bi("π*₀.₆ RECAP", "π*₀.₆ RECAP"), "26-04": bi("π₀.₇ / MEM", "π₀.₇ / MEM"),
                "26-09": bi("926 Peak", "926篇峰值"), "26-10": bi("Pi API Beta", "Pi API Beta"),
                "26-12": bi("π₁ Action-Native", "π₁ 动作原生"),
            },
        },
        "pi_quarterly_stack": {
            "quarters": ["24Q4", "25Q1", "25Q2", "25Q3", "25Q4", "26Q1", "26Q2", "26Q3", "26Q4"],
            "series": {
                "π₀": [3, 100, 93, 91, 291, 450, 818, 1186, 1404],
                "π₀.₅": [1, 31, 27, 34, 121, 261, 516, 821, 1094],
                "FAST": [0, 27, 23, 22, 91, 116, 231, 342, 359],
                "RTC": [0, 1, 0, 5, 16, 33, 66, 165, 283],
                "π*₀.₆": [0, 0, 1, 0, 12, 61, 96, 165, 160],
                "Hi Robot": [0, 18, 12, 15, 27, 49, 66, 90, 162],
            },
        },
        "milestones": [
            {"ym": "2025-04", "label": bi("π₀.₅", "π₀.₅"), "detail": bi("Open-world VLA established", "开放世界 VLA 确立"), "track": "PI"},
            {"ym": "2025-06", "label": bi("V-JEPA 2", "V-JEPA 2"), "detail": bi("Zero-shot 62h planning", "62h 微调零样本物理规划"), "track": "JEPA"},
            {"ym": "2025-11", "label": bi("LeJEPA / π*₀.₆", "LeJEPA / π*₀.₆"), "detail": bi("SIGReg & RECAP RL", "SIGReg 防坍缩 & 经验 RL"), "track": "JEPA"},
            {"ym": "2026-02", "label": bi("DreamZero", "DreamZero"), "detail": bi("Video-diffusion WAM wave", "视频扩散世界动作模型爆火"), "track": "WAM"},
            {"ym": "2026-03", "label": bi("LeWorldModel", "LeWorldModel"), "detail": bi("15M px-to-latent 48x", "15M 像素潜空间 48× 提速"), "track": "WAM"},
            {"ym": "2026-07", "label": bi("Claude Plays", "Claude Plays"), "detail": bi("Anthropic triggers RUA", "Anthropic 点燃 Agent 操控探索"), "track": "RUA"},
            {"ym": "2026-09", "label": bi("Isola RUA", "Isola RUA"), "detail": bi("Coding agents as robot I/O", "编码代理外设化触发 Q4 爆发"), "track": "RUA"},
            {"ym": "2026-12", "label": bi("π₁ Native", "π₁ 动作原生"), "detail": bi("8B MoT 413s horizon", "8B MoT 413s 视界跃迁"), "track": "PI"},
        ],
        "pi_horizon": [
            {"model": "π₀.₅", "date": "2025-04", "sec": 8, "label": bi("8s", "8 秒"), "note": bi("Unseen home generalization", "开放家庭零样本泛化")},
            {"model": "π₀.₇", "date": "2026-04", "sec": 39, "label": bi("39s (4.9x)", "39 秒 (4.9×)"), "note": bi("Multimodal prompting + MEM", "多模态提示 + MEM 记忆")},
            {"model": "π₁", "date": "2026-12", "sec": 413, "label": bi("413s · 6m53s (51.6x)", "6分53秒 (51.6×)"), "note": bi("8B action-native 4-modality MoT", "8B 动作原生 MoT 联合预训练")},
        ],
        "capability_latency_frontier": {
            "points": [
                {"name": "AMP1", "succ": 85.6, "hz": 0.20, "group": "RUA", "bench": "RoboLab-120", "note": bi("Apple AIML agentic policy + memory", "Apple AIML 代理操控策略 + 记忆库")},
                {"name": "GPT-6 Astra (RUA)", "succ": 74.8, "hz": 0.15, "group": "RUA", "bench": "RoboLab-120", "note": bi("Frontier LLM planning (multi-second lag)", "闭源前沿多模态长程规划，需多秒思考")},
                {"name": "Claude Fable 5.2", "succ": 64.9, "hz": 0.22, "group": "RUA", "bench": "RoboDojo", "note": bi("Strong recovery, low control frequency", "强推理与自纠错，但高频实时性不足")},
                {"name": "Leading VLA Policy", "succ": 49.2, "hz": 30.0, "group": "VLA", "bench": "RoboLab-120", "note": bi("30–50Hz reactive servo, weaker reasoning", "30–50Hz 高频控制但长程推理较弱")},
                {"name": "Baseline Policy", "succ": 46.2, "hz": 30.0, "group": "VLA", "bench": "RoboLab-120", "note": bi("Standard end-to-end baseline policy", "标准端到端策略基线")},
                {"name": "Video WAM", "succ": 42.9, "hz": 10.0, "group": "WAM", "bench": "RoboLab-120", "note": bi("Video rollout overhead still heavy", "视频生成推演较慢，仍处早期泛化爬坡")},
            ],
            "target_zone": {"label": bi("2027 Converged Zone (S2 + JEPA S1.5 + Flow S1)", "2027 融合目标区 (S2 + JEPA S1.5 + Flow S1)"), "hz_min": 15, "hz_max": 55, "succ_min": 80, "succ_max": 95},
        },
        "architecture_matrix": [
            {"paradigm": bi("End-to-End VLA", "端到端 VLA"), "hz": "20–50 Hz", "foresight": bi("Low (reactive; aided by MEM/RL)", "弱（开环反应为主，需 MEM/RL 补强）"), "models": "π₀, π₀.₅, π₁, OpenVLA, GR00T N1"},
            {"paradigm": bi("Pixel Video WAM", "像素视频 WAM"), "hz": "2–15 Hz", "foresight": bi("High (pixel rollouts, compute heavy)", "强（可视像素推演，算力消耗大）"), "models": "DreamZero, Cosmos 3, OpenWAM"},
            {"paradigm": bi("JEPA Latent WAM", "JEPA 潜空间 WAM"), "hz": "20–50 Hz", "foresight": bi("Very High (48x faster MPC planning)", "极强（丢弃像素噪声，规划提速 48×）"), "models": "V-JEPA 2-AC, V-JEPA 2.1, LeWorldModel"},
            {"paradigm": bi("Robot-Use Agent", "Robot-Use Agent"), "hz": "0.1–5 Hz", "foresight": bi("Reactive (tool/error rollback risk)", "弱（依赖真实报错回退，不可逆风险）"), "models": "OpenRUA, AMP1, PEAR, Fast-RUA"},
            {"paradigm": bi("2027 Hybrid (S2+S1.5+S1)", "2027 融合体 (S2+S1.5+S1)"), "hz": "1Hz / 50Hz", "foresight": bi("Optimal (Agent + JEPA Critic + Flow)", "最优（语义泛化 × 毫秒级潜空间 Critic）"), "models": "HandoffSelect, CaPtain, AMiND, VLAW"},
        ],
    }


def build_theses_and_meta(
    papers_list: list[dict[str, Any]],
    share_rows: list[dict[str, Any]],
    trajectories: list[dict[str, Any]],
    premium_cards: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    q_25_4 = next(x for x in share_rows if x["quarter"] == "2025-Q4")
    q_26_4 = next(x for x in share_rows if x["quarter"] == "2026-Q4")
    ij = next((r for r in trajectories if r["label"] == "I-JEPA"), {"m2025": 34.2, "m2026": 146.9, "accel_x": 4.3})
    vj2 = next((r for r in trajectories if r["label"] == "V-JEPA 2"), {"m2026": 135.5})
    wp = next((x for x in premium_cards if "WAM" in x["cohort"]["en"]), {"mean_lift_pct": 79.3, "fwci_lift_pct": 96.8})

    theses = [
        {
            "id": "thesis-share-shift", "num": "01",
            "kicker": bi("REGIME SHIFT · SHARE COMPRESSION", "结构转向 · 份额重构"),
            "stat": f"{q_25_4['shares']['VLA']}% → {q_26_4['shares']['VLA']}%",
            "title": bi("VLA still leads volume, but its incremental share halved in 12 months", "VLA 仍占绝对总量，但统治份额一年内被腰斩"),
            "body": bi(f"In 2025-Q4, VLAs captured {q_25_4['shares']['VLA']}% of new four-paradigm output. By 2026-Q4, WAM ({q_26_4['shares']['WAM']}%) and RUA ({q_26_4['shares']['RUA']}%) compressed VLA share to {q_26_4['shares']['VLA']}%.",
                       f"2025-Q4 具身四范式新增论文中 VLA 垄断了 {q_25_4['shares']['VLA']}%；但 2026-Q4 被 WAM（{q_26_4['shares']['WAM']}%）与 RUA（{q_26_4['shares']['RUA']}%）合力分流，VLA 占比回落至 {q_26_4['shares']['VLA']}%。"),
            "caveat": bi("Caveat: Absolute VLA quarterly output remains #1 (1,021 papers in Q4), yet marginal growth shifted to world models & agents.", "口径说明：总量仍居第一（2026 Q4 单季 1,021 篇），但增量增速重心已切向世界模型与代理系统。"),
            "jump_to": "#inflection", "topic": "WAM",
        },
        {
            "id": "thesis-citation-reaccel", "num": "02",
            "kicker": bi("MOMENTUM · RE-ACCELERATION", "引用动能 · 二次加速"),
            "stat": f"I-JEPA {ij['accel_x']}×",
            "title": bi("Foundations are not decaying: I-JEPA surged to 147 cites/mo in Year 4", "核心论文未老化：发布第四年引用流速反跳至 147/月"),
            "body": bi(f"I-JEPA (2023) annual run-rate jumped from {ij['m2025']}/mo (2025) to {ij['m2026']}/mo (2026). V-JEPA 2 runs at {vj2['m2026']}/mo, while PI scaled from 2 to 926 monthly unique citers.",
                       f"I-JEPA（2023）的年折算月均被引从 2025 年 {ij['m2025']}/月 跃升至 2026 年 {ij['m2026']}/月；V-JEPA 2 在 2026 跑出 {vj2['m2026']}/月；PI 月度独立施引从 2 篇飙至 926 篇。"),
            "caveat": bi("Caveat: Naive lifetime cites/month hides late-blooming surges and zero-cite newly released breakthroughs like π₁.", "传统『累计被引/总月数』会低估 2026 年才迎来爆发拐点的老论文与年末新论文（如 π₁ 刚发 0 引）。"),
            "jump_to": "#momentum", "topic": "JEPA",
        },
        {
            "id": "thesis-jepa-identity", "num": "03",
            "kicker": bi("IDENTITY FLIP · EMBODIED PIVOT", "身份反转 · 主流归属"),
            "stat": "+33.4 pp",
            "title": bi("JEPA pivoted from Image SSL baseline into a physical robotics engine", "JEPA 已从视觉自监督基线蜕变为具身物理世界引擎"),
            "body": bi("Across JEPA abstracts, Robotics (+33.4pp) and World Models (+29.8pp) displaced ImageNet probing (-21.5pp). RL in Robotics (17.9%) is now I-JEPA's #1 citing field.",
                       "在 JEPA 全谱系中，『Robotics & Action』与『World Model』占比暴涨 +33.4pp 与 +29.8pp，而『ImageNet 线性探测』(-21.5pp) 退场；I-JEPA 第一大施引学科已变为机器人 RL (17.9%)。"),
            "caveat": bi("Caveat: 86.1% of jepa.wiki incoming citations originate outside Meta/NYU—not a closed internal loop.", "jepa.wiki 引文图中 86.1% 施引入边来自 Meta/NYU 体系外，并非封闭『内部自引』。"),
            "jump_to": "#jepa-deep", "topic": "JEPA",
        },
        {
            "id": "thesis-wam-premium", "num": "04",
            "kicker": bi("SPILLOVER · COHORT LIFT", "技术溢出 · 溢价实证"),
            "stat": f"36.4% · +{wp['mean_lift_pct']}%",
            "title": bi("Over 1/3 of WAMs cite JEPA, posting +79.3% mean & +96.8% FWCI lift", "超 1/3 的 WAM 论文对话 JEPA，且均引与 FWCI 显著领先"),
            "body": bi(f"36.4% of WAM papers (34.2% external) and 11.8% of H2 VLAs cite JEPA. Within 2026 WAMs, JEPA-citing works average +{wp['mean_lift_pct']}% cites and +{wp['fwci_lift_pct']}% FWCI.",
                       f"2026 年已有 36.4% 的 WAM 论文（外部 34.2%）与 11.8% 下半年 VLA 引用 JEPA。同届 WAM 对照中，引用 JEPA 组篇均高 +{wp['mean_lift_pct']}%、FWCI 高 +{wp['fwci_lift_pct']}%。"),
            "caveat": bi("Honest Note: Identical 2.0 medians show heavy-tail & frontier-team selection (VLA 2025 median did rise 45 vs 31).", "科学审慎：两对照组中位被引同为 2.0，高均值反映头部基础模型团队选型聚集与引用长尾，非简单因果。"),
            "jump_to": "#jepa-deep", "topic": "WAM",
        },
        {
            "id": "thesis-asymmetry", "num": "05",
            "kicker": bi("GEOGRAPHY · CREATORS vs SCALE", "区域结构 · 源头 vs 落地"),
            "stat": "393 vs 100",
            "title": bi("US/EU lead theory creation & cites/paper; CN+HK+SG lead embodied scale", "美欧主导原创理论与单篇效率，中港新构成工程落地主阵地"),
            "body": bi("US ranks #1 in original JEPA authorship (255 vs CN 187), yet CN+HK+SG (393) far out-cite US (100) in embodied adoption. NVIDIA/Stanford lead RUA cites/paper 8–10x.",
                       "JEPA 原始作者美国第一（255 篇 vs 中国 187 篇），但在具身引用 JEPA 上中港新（393 篇）大幅反超美（100 篇）；RUA 中 NVIDIA/Stanford 单篇被引达清华/上交 8–10×。"),
            "caveat": bi("Note: OpenAlex institutional affiliation backfills lag on recent industry preprints (e.g., DreamZero, Cosmos 3).", "注：NVIDIA 等工业界 2026 下半年预印本在 OpenAlex 的机构字段存在延迟回填。"),
            "jump_to": "#asymmetry", "topic": "all",
        },
        {
            "id": "thesis-rua-gap", "num": "06",
            "kicker": bi("WHITESPACE · 2027 HYBRID", "蓝海断层 · 2027 融合"),
            "stat": "85.6% @ 0.2Hz",
            "title": bi("Slow Agents crush VLAs on accuracy, yet 99.1% lack fast physics rollouts", "Agent 慢思考准确率碾压 VLA，却缺 99.1% 尚未接入的世界预演"),
            "body": bi("AMP1 (85.6%) and Astra (74.8%) beat VLAs (49.2%) on RoboLab-120 at ~0.2Hz. Out of 660 RUA papers, only HandoffSelect embeds a fast JEPA physics critic.",
                       "AMP1（85.6%）与 Astra（74.8%）靠通用推理在 RoboLab-120 大幅领先 VLA（49.2%），但受限于多秒延迟；660 篇 RUA 中仅 HandoffSelect 引入 JEPA 预演。"),
            "caveat": bi("2027 Synthesis: RUA planner (S2) + 48x faster JEPA rollout critic (S1.5) + 50Hz Flow VLA (S1).", "S2（RUA）+ S1.5（JEPA 48× 潜空间预演 Critic）+ S1（50Hz Flow VLA）分层架构是 2027 核心突破口。"),
            "jump_to": "#asymmetry", "topic": "RUA",
        },
    ]

    p_meta = {
        "all": {
            "label": bi("All Paradigms", "全部全景"), "count": len(papers_list), "yoy_2026": "+465%",
            "total_cites": sum(r["c"] for r in papers_list),
            "headline": bi("VLA share halved in one year as World Action Models and Coding Agents take incremental momentum", "VLA 统治份额一年腰斩，世界模型与编码代理正接管增量重心"),
            "subtitle": bi(f"Synthesizing {len(papers_list):,} cleaned deduplicated papers and live monthly citations: exposing share shifts, citation re-acceleration, and whitespace—never raw paper dumps.", f"基于 {len(papers_list):,} 篇清洗去重文献与实时月度引用动态：拒绝简单堆砌论文清单，直接揭示份额迁移、二次加速与跨界断层。"),
            "kpis": [
                {"lbl": bi("VLA Share Compression", "VLA 新增占比变化"), "val": f"{q_25_4['shares']['VLA']}% → {q_26_4['shares']['VLA']}%", "note": bi("25Q4 -> 26Q4 incremental drop", "25Q4 → 26Q4 份额净降"), "accent": True},
                {"lbl": bi("I-JEPA 2026 Re-Accel", "I-JEPA 2026 引用加速"), "val": f"{ij['accel_x']}× ({ij['m2026']}/mo)", "note": bi(f"vs {ij['m2025']}/mo in 2025", f"对比 2025 {ij['m2025']}/月 反弹"), "accent": False},
                {"lbl": bi("JEPA in WAM Penetration", "WAM 中 JEPA 渗透率"), "val": "36.4%", "note": bi(f"2026 cohort FWCI +{wp['fwci_lift_pct']}%", f"2026 同届 FWCI +{wp['fwci_lift_pct']}%"), "accent": True},
                {"lbl": bi("RUA × JEPA Whitespace", "RUA × JEPA 未探空白"), "val": "99.1% Gap", "note": bi("Only 1 of 660 RUA uses JEPA", "660 篇中仅 1 篇显式融合"), "accent": False},
            ],
        },
        "VLA": {
            "label": bi("VLA", "VLA"), "count": sum(1 for r in papers_list if "VLA" in r["p"]), "yoy_2026": "+364.3%",
            "total_cites": sum(r["c"] for r in papers_list if "VLA" in r["p"]),
            "headline": bi("VLAs move past bolted-on VLMs toward latent world foresight and action-native pretraining", "VLA 告别『外挂 VLM』：份额见顶回落，加速融合潜世界模型与原生动作"),
            "subtitle": bi("OpenVLA and π₀ anchor citations, yet 11.8% of H2 2026 VLAs cite JEPA while π₁ debuts 4-modality action-native MoT.", "OpenVLA 与 π₀ 仍是引用基石，但下半年 11.8% 的 VLA 论文已开始直接引用 JEPA，且 π₁ 走向四模态动作原生联合预训练。"),
            "kpis": [
                {"lbl": bi("JEPA Adoption in VLA", "VLA 内部 JEPA 渗透"), "val": "0.7% → 11.8%", "note": bi("18x climb from 25H1 -> 26H2", "25H1 → 26H2 单调爬坡 18×"), "accent": True},
                {"lbl": bi("OpenVLA 2026 Pace", "OpenVLA 2026 月均引"), "val": "404 /mo", "note": bi("4,667 cites in 2026 alone", "2026 单年贡献 4,667 引"), "accent": False},
                {"lbl": bi("PI Physical Horizon", "PI 物理自主视界"), "val": "8s → 413s", "note": bi("51.6x jump from π₀.₅ to π₁", "π₀.₅ 到 π₁ 实现 51.6× 跨越"), "accent": True},
                {"lbl": bi("Median Cites (Maturity)", "中位被引 (成熟度)"), "val": "4.0", "note": bi("Deepest tail across 4 paradigms", "四大范式中长尾最深厚"), "accent": False},
            ],
        },
        "WAM": {
            "label": bi("WAM", "WAM"), "count": sum(1 for r in papers_list if "WAM" in r["p"]), "yoy_2026": "+14,600%",
            "total_cites": sum(r["c"] for r in papers_list if "WAM" in r["p"]),
            "headline": bi("World Action Models surge 147x YoY as pixel diffusion and JEPA latent planners converge", "WAM 一年暴增 147 倍：像素视频与 JEPA 潜空间双路线分庭抗礼"),
            "subtitle": bi("World-model robot papers grew 10x at ICLR 2027. DreamZero and Cosmos 3 push video synthesis; LeWorldModel speeds planning 48x.", "ICLR 2027 机器人投稿中含世界模型/视频预测者增长达 10×。DreamZero 与 Cosmos 3 验证像素上限，LeWorldModel 带来 48× 规划加速。"),
            "kpis": [
                {"lbl": bi("2026 Output Surge", "2026 年 YoY 产出增幅"), "val": "+14,600%", "note": bi("5 papers (2025) -> 740+ (2026)", "2025 仅 5 篇 → 2026 破 740 篇"), "accent": True},
                {"lbl": bi("Citing JEPA Directly", "直接引用 JEPA 占比"), "val": "36.4%", "note": bi("34.2% excluding JEPA authors", "外部非 JEPA 作者占 34.2%"), "accent": False},
                {"lbl": bi("JEPA Cohort FWCI", "引用 JEPA 组 FWCI"), "val": f"50.6 (+{wp['fwci_lift_pct']}%)", "note": bi("Mean 16.0 vs 8.9 (med 2.0)", "均值 16.0 vs 8.9 (中位同 2.0)"), "accent": True},
                {"lbl": bi("Latent Planning Speedup", "潜空间规划提速比"), "val": "48×", "note": bi("LeWorldModel 15M pixel-to-latent", "LeWorldModel 15M 端到端"), "accent": False},
            ],
        },
        "JEPA": {
            "label": bi("JEPA", "JEPA"), "count": sum(1 for r in papers_list if "JEPA" in r["p"]), "yoy_2026": "+863.5%",
            "total_cites": sum(r["c"] for r in papers_list if "JEPA" in r["p"]),
            "headline": bi("JEPA flips identity: Robotics RL is now the #1 global citing field as foundations re-accelerate", "JEPA 身份彻底翻转：机器人 RL 已成第一施引学科，老基石二次加速"),
            "subtitle": bi("From visual SSL to physical AI backbone: 86.1% external graph citations, with V-JEPA 2 sustaining 135.5 cites/mo in 2026.", "从图像掩码自监督跨界成为物理 AI 引擎：86.1% 核心图引用来自体系外，V-JEPA 2 在 2026 年跑出 135.5/月高流速。"),
            "kpis": [
                {"lbl": bi("I-JEPA Robotics Share", "I-JEPA 机器人学科占比"), "val": "17.9% (#1)", "note": bi("425 of 2,369 global cites", "425 / 2,369 全球全学科引"), "accent": True},
                {"lbl": bi("External Community Cites", "体系外团队施引比例"), "val": "86.1%", "note": bi("Adoption outside Meta / NYU", "Meta/NYU 以外主流采纳"), "accent": False},
                {"lbl": bi("Abstract Topic Shift", "研究主题重心迁移"), "val": "+33.4 / -21.5pp", "note": bi("Robotics surge vs ImageNet drop", "具身规划飙升 vs ImageNet 退潮"), "accent": True},
                {"lbl": bi("Citation Gini (h=36)", "引文分布基尼系数"), "val": "0.903", "note": bi("Top 10 capture 60.1% of cites", "Top10 占 60.1% · 强枢纽结构"), "accent": False},
            ],
        },
        "RUA": {
            "label": bi("RUA", "RUA"), "count": sum(1 for r in papers_list if "RUA" in r["p"]), "yoy_2026": "+3,625%",
            "total_cites": sum(r["c"] for r in papers_list if "RUA" in r["p"]),
            "headline": bi("Post-scrubbing RUA: high-IQ slow coding agents await local real-time speed and physics critics", "剔除传统 VLA 噪音后看 RUA：高智商慢思考亟需『本地实时化 + 物理预演』"),
            "subtitle": bi("Scrubbed OpenVLA/GR00T N1/LIBERO false tags. After Isola's Sept manifesto, output hit 166/mo—but 99.1% still lack JEPA foresight.", "已清洗原榜单混入的非编码代理条目。Isola 9 月宣言引爆单月 166 篇浪潮，但与 JEPA 交集仅 1 篇。"),
            "kpis": [
                {"lbl": bi("Post-Manifesto Surge", "9 月宣言后月产出暴涨"), "val": "15 → 166 /mo", "note": bi("Over 70% published in 2026 Q4", "Q4 产出占比超全库七成"), "accent": True},
                {"lbl": bi("RoboLab Zero-Shot", "RoboLab 零样本胜率"), "val": "AMP1 85.6%", "note": bi("+36.4pp over leading VLAs", "领先 VLA (49.2%) +36.4pp"), "accent": False},
                {"lbl": bi("Strict RUA Concentration", "Strict 头部集中度"), "val": "97.3%", "note": bi("Early nascent wave top-10 share", "处于典型新范式萌芽早期"), "accent": True},
                {"lbl": bi("US vs APAC Cites/Paper", "美欧 vs 亚洲产出单引"), "val": "125–174 vs 16–23", "note": bi("US labs lead canonical designs", "NVIDIA/Stanford 偏原创定义"), "accent": False},
            ],
        },
        "PI": {
            "label": bi("Physical Intelligence π", "Physical Intelligence π"), "count": sum(1 for r in papers_list if "PI" in r["p"]), "yoy_2026": "51.6× Horizon",
            "total_cites": 11357,
            "headline": bi("PI's real moat is compounding ecosystem gravity: 2 -> 926 monthly unique citing papers", "PI 的真正壁垒不在单篇高引，而在 26 个月『2 → 926 篇/月』的独立施引复利"),
            "subtitle": bi("China scholars contribute 46.2% of PI's 6,120 unique citers; Top 6 papers compounded to 3,462 citations in Q4 2026 alone.", "6,120 篇独立施引文献中有 46.2% 来自中国学界；Top 6 论文在 2026 Q4 单季贡献 3,462 引，直至 π₁ 走向闭源 API 博弈。"),
            "kpis": [
                {"lbl": bi("Monthly Citers Peak", "月度新增独立施引峰值"), "val": "926 /mo (26-09)", "note": bi("Dec 17d=528 (~963 full mo)", "26-12 前17天 528 (折算~963)"), "accent": True},
                {"lbl": bi("26Q4 Top-6 Compounding", "26Q4 Top-6 单季被引"), "val": "3,462", "note": bi("π₀+π₀.₅+FAST+RTC+π*₀.₆+Hi", "栈内 6 篇协同发力"), "accent": False},
                {"lbl": bi("50% Progress Horizon", "物理任务 50% 视界"), "val": "8s → 39s → 413s", "note": bi("51.6x stretch in 20 months", "20 个月扩展 51.6 倍"), "accent": True},
                {"lbl": bi("China Unique Citer Share", "中国学者独立施引占比"), "val": "46.2%", "note": bi("1.86 co-citations/paper in stack", "栈内论文共引密度 1.86 篇/文"), "accent": False},
            ],
        },
    }
    return theses, p_meta
