/* Embodied AI Pulse 2026 — Insight-First Bilingual (EN-Default) Application Controller */
(function () {
  "use strict";

  const I18n = () => window.EAII18n;
  const L = (v, lang) => I18n().L(v, lang);
  const T = (k, lang, vars) => I18n().t(k, lang, vars);

  const TOPIC_ORDER = ["all", "VLA", "WAM", "JEPA", "RUA", "PI"];
  const COLORS = {
    all: "#8b7cf6",
    VLA: "#338ced",
    WAM: "#e76624",
    JEPA: "#00a888",
    RUA: "#e5a00d",
    PI: "#e24d8b",
  };
  const TOPIC_SHORT = {
    all: { en: "All Paradigms", zh: "全部全景" },
    VLA: "VLA",
    WAM: "WAM",
    JEPA: "JEPA",
    RUA: "RUA",
    PI: "Physical Intelligence π",
  };

  const urlLang = new URLSearchParams(window.location.search).get("lang");
  const storedLang = (() => { try { return localStorage.getItem("eai_pulse_lang"); } catch (_) { return null; } })();
  const initialLang = (urlLang === "zh" || urlLang === "en") ? urlLang : (storedLang === "zh" ? "zh" : "en");

  const state = {
    lang: initialLang,
    topic: "all",
    inflectionMode: "share",
    inflectionScale: "log",
    momentumMode: "accel",
    piMode: "monthly",
    jepaShiftMode: "delta",
    orgMode: "rua",
    frontierMode: "compute",
    insightTag: "all",
    scatterMetric: "vel",
    scatterWin: "all",
    scatterJepaOnly: false,
    top10Cohort: "all",
    top10Mode: "vel",
    lbQuery: "",
    lb2026: false,
    lbJepa: false,
    lbCode: false,
    lbStrictRua: false,
    lbFeatured: false,
    lbSort: "c",
    lbAsc: false,
    lbPage: 1,
    pageSize: 40,
  };

  const DATA = { papers: [], byId: new Map(), trends: null, insights: null, reports: null, meta: null, changelog: [] };
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const fmtNum = (n) => Number(n || 0).toLocaleString("en-US");
  const fmtShort = (n) => (Number(n || 0) >= 1000 ? (Number(n) / 1000).toFixed(Number(n) >= 10000 ? 0 : 1) + "k" : String(Math.round(Number(n || 0))));
  const shortTitle = (t, max = 58) => (!t ? "" : t.length > max ? t.slice(0, max - 1) + "…" : t);
  const getTopicPapers = (topic) => (topic === "all" ? DATA.papers : DATA.papers.filter((p) => p.p.includes(topic)));
  const paperTakeaway = (p, lang) => (lang === "zh" ? (p.tk_zh || p.tk) : (p.tk || p.tk_zh)) || "";

  function initThemeAndLang() {
    $("#modeToggle").addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-mode") === "light" ? "dark" : "light";
      document.documentElement.setAttribute("data-mode", next);
      try { localStorage.setItem("eai_pulse_mode", next); } catch (_) {}
    });
    $("#langToggle").addEventListener("click", () => {
      setLang(state.lang === "en" ? "zh" : "en");
    });
  }

  function renderAllSections() {
    if (!DATA.meta) return;
    const lang = state.lang;
    $("#syncPill").textContent = `Sync ${DATA.meta.snapshot_date}`;
    $("#footUpdated").textContent = T("footSyncTpl", lang, { d: DATA.meta.last_updated, n: fmtNum(DATA.meta.total_papers) });
    renderTabs();
    renderHeroAndTheses();
    renderInflectionSection();
    renderMomentumSection();
    renderMaturitySpectrum();
    renderJepaDeepSection();
    renderAsymmetrySection();
    renderInsights();
    renderExplorerScatter();
    renderTop10();
    renderLeaderboard();
    renderReportsAndGallery();
  }

  function setLang(lang) {
    state.lang = lang === "zh" ? "zh" : "en";
    try { localStorage.setItem("eai_pulse_lang", state.lang); } catch (_) {}
    I18n().applyStatic(state.lang);
    renderAllSections();
  }

  function setTopic(topic, updateHash = true) {
    if (!TOPIC_ORDER.includes(topic)) topic = "all";
    state.topic = topic;
    state.lbPage = 1;
    document.documentElement.setAttribute("data-topic", topic);
    if (updateHash) history.replaceState(null, "", "#" + topic.toLowerCase());
    renderTabs();
    renderHeroAndTheses();
    renderInflectionSection();
    renderMomentumSection();
    renderExplorerScatter();
    renderTop10();
    renderLeaderboard();
  }

  function renderTabs() {
    const lang = state.lang, counts = DATA.meta.paradigm_counts || {};
    $("#paradigmTabs").innerHTML = TOPIC_ORDER.map((t) => `
      <button type="button" class="tab-btn ${state.topic === t ? "active" : ""}" data-topic-btn="${t}">
        <span class="tab-dot" style="background:${COLORS[t]}"></span>
        <span>${esc(L(TOPIC_SHORT[t], lang))}</span>
        <span class="tab-cnt">${fmtNum(counts[t] ?? getTopicPapers(t).length)}</span>
      </button>`).join("");
    $("#paradigmTabs").querySelectorAll("[data-topic-btn]").forEach((btn) => {
      btn.addEventListener("click", () => setTopic(btn.dataset.topicBtn));
    });
    $("#tabMeta").textContent = T("tabMetaTpl", lang, { n: fmtNum(DATA.meta.total_papers), t: DATA.meta.total_theses, d: DATA.meta.snapshot_date });
  }

  function renderHeroAndTheses() {
    const lang = state.lang, pm = DATA.trends.paradigm_meta[state.topic] || DATA.trends.paradigm_meta.all;
    $("#heroEyebrow").textContent = `INSIGHT OBSERVATORY · ${state.topic.toUpperCase()} VIEW`;
    $("#heroTitle").textContent = L(pm.headline, lang);
    $("#heroSub").textContent = L(pm.subtitle, lang);

    $("#heroKpis").innerHTML = (pm.kpis || []).map((k) => `
      <div class="kpi-tile ${k.accent ? "accent" : ""}">
        <div class="k-lbl">${esc(L(k.lbl, lang))}</div>
        <div class="k-val num">${esc(k.val)}</div>
        <div class="k-note">${esc(L(k.note, lang))}</div>
      </div>`).join("");

    $("#thesesGrid").innerHTML = (DATA.trends.executive_theses || []).map((th) => {
      const matched = state.topic !== "all" && th.topic === state.topic;
      return `
        <button type="button" class="thesis-card ${matched ? "matched" : ""}" data-jump="${esc(th.jump_to)}">
          <div class="th-top">
            <span class="th-num">THESIS ${esc(th.num)}</span>
            <span class="th-kicker">${esc(L(th.kicker, lang))}</span>
          </div>
          <div class="th-stat num">${esc(th.stat)}</div>
          <h3 class="th-title">${esc(L(th.title, lang))}</h3>
          <p class="th-body">${esc(L(th.body, lang))}</p>
          <div class="th-caveat">${esc(L(th.caveat, lang))}</div>
          <span class="th-jump">${esc(T("thesisJump", lang))}</span>
        </button>`;
    }).join("");

    $("#thesesGrid").querySelectorAll("[data-jump]").forEach((card) => {
      card.addEventListener("click", () => {
        const target = document.querySelector(card.dataset.jump);
        if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });
  }

  function renderInflectionSection() {
    $("#inflectionScaleToggle").hidden = state.inflectionMode !== "monthly";
    const meta = window.EAICharts.renderInflection($("#inflectionSvg"), $("#inflectionTip"), $("#inflectionWrap"), DATA.trends, state, COLORS);
    $("#inflectionTitle").textContent = meta.title;
    $("#inflectionDesc").textContent = meta.desc;
    $("#inflectionNote").textContent = meta.note;
    $("#inflectionLegend").innerHTML = (meta.legends || []).map((lg) =>
      `<span class="leg-chip"><i class="leg-sw" style="background:${lg.col}"></i>${esc(lg.lbl)}</span>`
    ).join("") + (state.inflectionMode === "monthly" ? `<span class="leg-chip muted">${esc(T("infProjLegend", state.lang))}</span>` : "");
  }

  function renderMomentumSection() {
    const m1 = window.EAICharts.renderMomentum($("#momentumSvg"), $("#momentumTip"), $("#momentumWrap"), DATA.trends, state, COLORS);
    $("#momentumTitle").textContent = m1.title;
    $("#momentumDesc").textContent = m1.desc;
    $("#momentumFoot").innerHTML = m1.foot || "";

    const m2 = window.EAICharts.renderPiMonthly($("#piSvg"), $("#piTip"), $("#piWrap"), DATA.trends, state.piMode, COLORS, state.lang);
    $("#piTitle").textContent = m2.title;
    $("#piDesc").textContent = m2.desc;
    $("#piFoot").textContent = m2.foot || "";
  }

  function renderMaturitySpectrum() {
    const lang = state.lang, cols = [COLORS.RUA, COLORS.JEPA, COLORS.WAM, COLORS.VLA];
    $("#maturityGrid").innerHTML = (DATA.trends.concentration_metrics || []).map((m, idx) => `
      <div class="mat-card">
        <div class="mat-top">
          <h4>${esc(L(m.label, lang))}</h4>
          <span class="mat-stage">${esc(L(m.stage, lang))}</span>
        </div>
        <div class="mat-bar-lbl"><span>${esc(T("matConcLbl", lang))}</span><b class="num">${m.top10_share}%</b></div>
        <div class="mat-track"><div class="mat-fill" style="width:${m.top10_share}%;background:${cols[idx % cols.length]}"></div></div>
        <div class="mat-kpis">
          <div><span>${esc(T("matMeanLbl", lang))}</span><b>${m.mean}</b></div>
          <div><span>${esc(T("matMedLbl", lang))}</span><b>${m.median}</b></div>
          <div><span>${esc(T("matHgLbl", lang))}</span><b>${m.h} / ${m.g}</b></div>
        </div>
        <p class="mat-note">${m.gini ? `${esc(T("matGiniPre", lang))} ${m.gini} · ` : ""}${esc(L(m.note, lang))}</p>
      </div>`).join("");
  }

  function renderJepaDeepSection() {
    const lang = state.lang;
    window.EAICharts.renderJepaPenetration($("#jepaPenSvg"), $("#jepaPenTip"), $("#jepaPenWrap"), DATA.trends, COLORS, lang);

    const prem = DATA.trends.jepa_impact_premium || [];
    $("#jepaPremiumBox").innerHTML = prem.map((c) => {
      const maxMean = Math.max(c.mean_jepa, c.mean_ctrl, 1), maxFwci = Math.max(c.fwci_jepa, c.fwci_ctrl, 1);
      const medLbl = T("premMed", lang);
      return `
        <div class="ab-card">
          <div class="ab-head">
            <strong>${esc(L(c.cohort, lang))} <span class="muted" style="font-size:11px">(n=${c.n_jepa} vs ${fmtNum(c.n_ctrl)})</span></strong>
            <div class="ab-badges">
              <span class="ab-badge">${esc(T("premMeanLift", lang))} +${c.mean_lift_pct}%</span>
              <span class="ab-badge">FWCI +${c.fwci_lift_pct}%</span>
            </div>
          </div>
          <div class="ab-bars">
            <div class="ab-row">
              <span class="muted">${esc(T("premMeanJepa", lang))}</span>
              <div class="ab-track"><div class="ab-fill" style="width:${(c.mean_jepa / maxMean * 100).toFixed(1)}%;background:${COLORS.JEPA}"></div></div>
              <span class="ab-num">${c.mean_jepa} (${medLbl} ${c.median_jepa})</span>
            </div>
            <div class="ab-row">
              <span class="muted">${esc(T("premMeanCtrl", lang))}</span>
              <div class="ab-track"><div class="ab-fill" style="width:${(c.mean_ctrl / maxMean * 100).toFixed(1)}%;background:var(--ink3)"></div></div>
              <span class="ab-num">${c.mean_ctrl} (${medLbl} ${c.median_ctrl})</span>
            </div>
            <div class="ab-row">
              <span class="muted">${esc(T("premFwciJepa", lang))}</span>
              <div class="ab-track"><div class="ab-fill" style="width:${(c.fwci_jepa / maxFwci * 100).toFixed(1)}%;background:${COLORS.WAM}"></div></div>
              <span class="ab-num">${c.fwci_jepa} vs ${c.fwci_ctrl}</span>
            </div>
          </div>
        </div>`;
    }).join("");

    const shMeta = window.EAICharts.renderJepaShift($("#jepaShiftSvg"), $("#jepaShiftTip"), $("#jepaShiftWrap"), DATA.trends, state.jepaShiftMode, COLORS, lang);
    $("#jepaShiftTitle").textContent = shMeta.title;
    $("#jepaShiftDesc").textContent = shMeta.desc;

    const rows = DATA.trends.jepa_core_matrix || [];
    const cellBg = (val, max, col) => {
      const pct = Math.min(48, Math.round((val / Math.max(1, max)) * 48));
      return pct > 2 ? `background:color-mix(in srgb, ${col} ${pct}%, transparent)` : "";
    };
    $("#jepaCoreMatrixTable").innerHTML = `
      <thead>
        <tr>
          <th>${esc(T("heatColPaper", lang))}</th>
          <th class="num">VLA</th>
          <th class="num">WAM</th>
          <th class="num">${esc(T("heatColUnion", lang))}</th>
          <th class="num">${esc(T("heatColSelf", lang))}</th>
          <th class="num">${esc(T("heatColRatio", lang))}</th>
        </tr>
      </thead>
      <tbody>
        ${rows.map((r) => `
          <tr>
            <td><strong>${esc(r.label.split(" (")[0])}</strong><span class="heat-role">${esc(L(r.role, lang))}</span></td>
            <td class="num heat-cell" style="${cellBg(r.vla, 150, COLORS.VLA)}">${r.vla}</td>
            <td class="num heat-cell" style="${cellBg(r.wam, 130, COLORS.WAM)}">${r.wam}</td>
            <td class="num heat-cell" style="${cellBg(r.embodied, 255, COLORS.JEPA)}">${r.embodied}</td>
            <td class="num muted">${r.jepa_self}</td>
            <td class="num" style="color:${r.ext_ratio >= 1 ? COLORS.JEPA : "var(--ink3)"};font-weight:700">${r.ext_ratio}×</td>
          </tr>`).join("")}
      </tbody>`;
  }

  function renderAsymmetrySection() {
    const lang = state.lang;
    const om = window.EAICharts.renderOrgQuadrant($("#orgSvg"), $("#orgTip"), $("#orgWrap"), DATA.trends, state.orgMode, COLORS, lang);
    $("#orgTitle").textContent = om.title;
    $("#orgDesc").textContent = om.desc;
    $("#orgFoot").textContent = om.foot;

    const isComp = state.frontierMode === "compute";
    $("#frontierChartPane").hidden = !isComp;
    $("#frontierMatrixPane").hidden = isComp;
    if (isComp) {
      $("#frontierTitle").textContent = T("frTitleComp", lang);
      $("#frontierDesc").textContent = T("frDescComp", lang);
      window.EAICharts.renderCapabilityFrontier($("#frontierSvg"), $("#frontierTip"), $("#frontierWrap"), DATA.trends, COLORS, lang);
    } else {
      $("#frontierTitle").textContent = T("frTitleHoriz", lang);
      $("#frontierDesc").textContent = T("frDescHoriz", lang);
      const ph = DATA.trends.pi_horizon || [];
      $("#piHorizonBox").innerHTML = `
        <div class="horizon-head"><span>${esc(T("horizHeadLbl", lang))}</span><span>8s → 413s (51.6×)</span></div>
        <div class="horizon-bars">
          ${ph.map((h) => `
            <div class="hb-row">
              <strong>${esc(h.model)} (${h.date.slice(2)})</strong>
              <div class="hb-track"><div class="hb-fill" style="width:${Math.max(4, (h.sec / 413) * 100).toFixed(1)}%"></div></div>
              <span class="num" style="text-align:right">${esc(L(h.label, lang))}</span>
            </div>`).join("")}
        </div>`;
      $("#archMatrixTable").innerHTML = `
        <thead><tr><th>${esc(T("matColRoute", lang))}</th><th>${esc(T("matColHz", lang))}</th><th>${esc(T("matColFore", lang))}</th><th>${esc(T("matColRep", lang))}</th></tr></thead>
        <tbody>${(DATA.trends.architecture_matrix || []).map((r) => `
          <tr><td>${esc(L(r.paradigm, lang))}</td><td class="num">${esc(r.hz)}</td><td>${esc(L(r.foresight, lang))}</td><td><code>${esc(r.models)}</code></td></tr>`).join("")}
        </tbody>`;
    }
  }

  function renderInsights() {
    const lang = state.lang, tags = DATA.insights.tags || [];
    const tagMap = new Map(tags.map((tg) => [tg.id, tg]));
    $("#insightFilters").innerHTML = tags.map((tg) => `
      <button type="button" class="chip-btn ${state.insightTag === tg.id ? "active" : ""}" data-ins-tag="${esc(tg.id)}">${esc(L(tg, lang))}</button>`).join("");
    $("#insightFilters").querySelectorAll("[data-ins-tag]").forEach((b) => {
      b.addEventListener("click", () => { state.insightTag = b.dataset.insTag; renderInsights(); });
    });

    const list = (DATA.insights.insights || []).filter((it) => state.insightTag === "all" || it.tag_id === state.insightTag);
    $("#insightsGrid").innerHTML = list.map((it) => `
      <article class="insight-card">
        <div class="ins-top">
          <span class="ins-src">${esc(it.source)} · ${esc(it.date)}</span>
          <span class="ins-verdict">${esc(L(it.verdict, lang))}</span>
        </div>
        <h3>${esc(L(it.title, lang))}</h3>
        <div class="ins-metrics">${(it.metrics || []).map((m) => `<span class="ins-chip">${esc(L(m, lang))}</span>`).join("")}</div>
        <ul class="ins-bullets">${(it.bullets || []).map((b) => `<li>${esc(L(b, lang))}</li>`).join("")}</ul>
        <div class="ins-foot"><span class="tag-pill">${esc(L(tagMap.get(it.tag_id), lang) || it.tag_id)}</span><a class="ins-link" href="${esc(it.url)}" target="_blank" rel="noopener">${esc(T("insSourceBtn", lang))}</a></div>
      </article>`).join("");
  }

  function renderExplorerScatter() {
    const lang = state.lang;
    const stat = window.EAICharts.renderScatter($("#scatterSvg"), $("#scatterTip"), $("#scatterWrap"), DATA.papers, DATA.byId, state, COLORS, openPaperModal);
    const metricName = T(state.scatterMetric === "vel" ? "scatVelBtn" : (state.scatterMetric === "c" ? "scatCiteBtn" : "scatStarBtn"), lang);
    const winLabel = T(state.scatterWin === "2026" ? "scat26Btn" : "scatAllBtn", lang);
    $("#scatterSubtitle").textContent = T("scatSubTpl", lang, { m: metricName, w: winLabel });
    $("#scatterCountNote").textContent = stat.plottedLen < stat.totalMatching
      ? T("scatCountSampleTpl", lang, { p: fmtNum(stat.plottedLen), t: fmtNum(stat.totalMatching) })
      : T("scatCountAllTpl", lang, { n: fmtNum(stat.totalMatching) });
  }

  function renderTop10() {
    const lang = state.lang;
    let pool = getTopicPapers(state.topic);
    if (state.top10Cohort === "2026") pool = pool.filter((p) => p.d >= "2026-01-01");
    const ranked = [...pool].sort((a, b) => (b[state.top10Mode] - a[state.top10Mode]) || (b.c - a.c) || b.d.localeCompare(a.d)).slice(0, 10);
    if (!ranked.length) return;

    const leader = ranked[0], unitMo = T("unitMo", lang);
    const mLbl = T(state.top10Mode === "vel" ? "colVelShort" : (state.top10Mode === "c" ? "pmTotalCites" : "pmStars"), lang);
    const mVal = state.top10Mode === "vel" ? `${leader.vel} ${unitMo}` : fmtNum(leader[state.top10Mode]);

    $("#leaderCard").innerHTML = `
      <div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
          <span class="rank-badge r1">#1 LEADER (${esc(T(state.top10Cohort === "2026" ? "leaderCoh26" : "leaderCohAll", lang))})</span>
          <div>${leader.p.map((t) => `<span class="tag-pill ${t}">${t}</span>`).join("")}${leader.j ? `<span class="tag-pill jepa-cite">Cites JEPA</span>` : ""}</div>
        </div>
        <h3 class="leader-title" id="leaderOpenBtn">${esc(leader.t)}</h3>
        <div class="leader-meta"><span>${esc(leader.o || "arXiv")}</span> · <span>${esc(leader.v)}</span> · <span>${esc(leader.d)}</span></div>
      </div>
      <p class="leader-takeaway">${esc(paperTakeaway(leader, lang) || T("leaderDefaultTk", lang))}</p>
      <div class="leader-stats">
        <div><span>${esc(mLbl)}</span><strong>${mVal}</strong></div>
        <div><span>${esc(T("colCitesShort", lang))}</span><strong>${fmtNum(leader.c)}</strong></div>
        <div><span>GitHub ★</span><strong>${leader.s > 0 ? fmtNum(leader.s) : "—"}</strong></div>
      </div>
      <div class="leader-links">
        ${leader.u ? `<a class="btn-link primary" href="${esc(leader.u)}" target="_blank" rel="noopener">${esc(T("leaderReadBtn", lang))}</a>` : ""}
        ${leader.g ? `<a class="btn-link" href="https://github.com/${esc(leader.g)}" target="_blank" rel="noopener">GitHub (${fmtNum(leader.s)}★)</a>` : ""}
        <button type="button" class="btn-link" id="leaderDetailBtn">${esc(T("leaderDetailBtn", lang))}</button>
      </div>`;

    $("#leaderOpenBtn").addEventListener("click", () => openPaperModal(leader));
    $("#leaderDetailBtn").addEventListener("click", () => openPaperModal(leader));

    const tbody = $("#top10Body");
    tbody.innerHTML = ranked.slice(1).map((p, idx) => {
      const rank = idx + 2, rCls = rank === 2 ? "r2" : (rank === 3 ? "r3" : "");
      return `
        <tr data-pid="${esc(p.id)}">
          <td class="num"><span class="rank-badge ${rCls}">#${rank}</span></td>
          <td><span class="p-title-cell">${esc(shortTitle(p.t, 64))}</span><span class="p-sub-cell">${esc(p.o || p.v || "arXiv")} · ${esc(p.d)}</span></td>
          <td>${p.p.slice(0, 2).map((t) => `<span class="tag-pill ${t}">${t}</span>`).join("")}</td>
          <td class="num">${p.vel.toFixed(1)}</td>
          <td class="num">${fmtNum(p.c)}</td>
          <td class="num">${p.s > 0 ? fmtShort(p.s) : "—"}</td>
        </tr>`;
    }).join("");
    tbody.querySelectorAll("tr").forEach((tr) => tr.addEventListener("click", () => openPaperModal(DATA.byId.get(tr.dataset.pid))));
  }

  function getFilteredLeaderboard() {
    let list = getTopicPapers(state.topic);
    if (state.lb2026) list = list.filter((p) => p.d.startsWith("2026"));
    if (state.lbJepa) list = list.filter((p) => p.j || p.p.includes("JEPA"));
    if (state.lbCode) list = list.filter((p) => p.s > 0 || p.g);
    if (state.lbStrictRua) list = list.filter((p) => p.rs);
    if (state.lbFeatured) list = list.filter((p) => p.f);
    if (state.lbQuery.trim()) {
      const q = state.lbQuery.trim().toLowerCase();
      list = list.filter((p) => p.t.toLowerCase().includes(q) || p.id.toLowerCase().includes(q) || p.o.toLowerCase().includes(q) || (p.tk || "").toLowerCase().includes(q) || (p.tk_zh || "").toLowerCase().includes(q));
    }
    const col = state.lbSort, dir = state.lbAsc ? 1 : -1;
    return [...list].sort((a, b) => (col === "d" ? a.d.localeCompare(b.d) * dir : ((a[col] || 0) - (b[col] || 0)) * dir));
  }

  function renderLeaderboard() {
    const lang = state.lang, filtered = getFilteredLeaderboard(), total = filtered.length;
    const totalPages = Math.max(1, Math.ceil(total / state.pageSize));
    if (state.lbPage > totalPages) state.lbPage = totalPages;
    const start = (state.lbPage - 1) * state.pageSize, rows = filtered.slice(start, start + state.pageSize);

    $("#lbBody").innerHTML = rows.map((p, idx) => {
      const tk = paperTakeaway(p, lang);
      return `
        <tr data-pid="${esc(p.id)}">
          <td class="num muted">${start + idx + 1}</td>
          <td><span class="p-title-cell">${esc(shortTitle(p.t, 82))}</span><span class="p-sub-cell">${esc(p.id)} · ${esc(p.v)}${tk ? " — " + esc(shortTitle(tk, 64)) : ""}</span></td>
          <td>${esc(p.o || "—")}</td>
          <td>${p.p.map((t) => `<span class="tag-pill ${t}">${t}</span>`).join("")}${p.j ? `<span class="tag-pill jepa-cite">JEPA↑</span>` : ""}</td>
          <td class="num">${esc(p.d)}</td>
          <td class="num"><b>${fmtNum(p.c)}</b></td>
          <td class="num">${p.vel.toFixed(1)}</td>
          <td class="num">${p.s > 0 ? fmtNum(p.s) : "—"}</td>
        </tr>`;
    }).join("") || `<tr><td colspan="8" style="text-align:center;padding:22px" class="muted">${esc(T("lbEmpty", lang))}</td></tr>`;

    $("#lbBody").querySelectorAll("tr[data-pid]").forEach((tr) => tr.addEventListener("click", () => openPaperModal(DATA.byId.get(tr.dataset.pid))));
    $("#lbStatus").textContent = T("lbStatusTpl", lang, { t: fmtNum(total), a: fmtNum(total ? start + 1 : 0), b: fmtNum(Math.min(start + state.pageSize, total)) });
    $("#pageInfo").textContent = `${state.lbPage} / ${totalPages}`;
    $("#prevPage").disabled = state.lbPage <= 1;
    $("#nextPage").disabled = state.lbPage >= totalPages;
    $$("#fullTable th.sortable").forEach((th) => th.classList.toggle("active", th.dataset.sort === state.lbSort));
  }

  function openChartModal(chartId, archiveRef = "") {
    const lang = state.lang, ch = (DATA.reports.charts || []).find((c) => c.id === chartId);
    if (!ch) return;
    $("#cmTitle").textContent = L(ch.title, lang);
    $("#cmCaption").textContent = (archiveRef ? `${T("cmArchivePre", lang)} ${archiveRef} · ` : "") + L(ch.caption, lang);
    $("#cmImg").src = "./" + ch.src;
    $("#cmImg").alt = L(ch.title, lang);
    $("#chartModal").hidden = false;
  }

  function renderReportsAndGallery() {
    const lang = state.lang;
    $("#reportsGrid").innerHTML = (DATA.reports.reports || []).map((rep) => `
      <button type="button" class="report-card rep-btn" data-chart-id="${esc(rep.linked_chart_id)}" data-archive="${esc(rep.archive_ref || "")}">
        <span class="rep-badge" style="background:color-mix(in srgb, ${rep.accent} 16%, transparent);color:${rep.accent}">${esc(rep.badge)}</span>
        <h3>${esc(L(rep.title, lang))}</h3>
        <p>${esc(L(rep.summary, lang))}</p>
        <div class="rep-tags">${(rep.highlights || []).map((h) => `<span>• ${esc(L(h, lang))}</span>`).join("")}</div>
        <span class="rep-open">${esc(T("repOpenBtn", lang))}</span>
      </button>`).join("");

    $("#galleryGrid").innerHTML = (DATA.reports.charts || []).map((ch) => `
      <button type="button" class="gal-card" data-chart-id="${esc(ch.id)}">
        <img src="./${esc(ch.src)}" alt="${esc(L(ch.title, lang))}" loading="lazy" />
        <div class="gal-body"><div class="gal-tag">${esc(ch.tag)}</div><div class="gal-title">${esc(L(ch.title, lang))}</div></div>
      </button>`).join("");

    $("#reportsGrid").querySelectorAll("[data-chart-id]").forEach((btn) => {
      btn.addEventListener("click", () => openChartModal(btn.dataset.chartId, btn.dataset.archive));
    });
    $("#galleryGrid").querySelectorAll("[data-chart-id]").forEach((btn) => {
      btn.addEventListener("click", () => openChartModal(btn.dataset.chartId));
    });
  }

  function openPaperModal(p) {
    if (!p) return;
    const lang = state.lang;
    $("#pmBadges").innerHTML = p.p.map((t) => `<span class="tag-pill ${t}">${t}</span>`).join("") + (p.j ? `<span class="tag-pill jepa-cite">${lang === "zh" ? "引用 JEPA" : "Cites JEPA"}</span>` : "");
    $("#pmTitle").textContent = p.t;
    $("#pmMeta").textContent = `${p.id} · ${p.d} · ${p.v}${p.o ? " · " + p.o : ""}${p.js ? " · " + p.js : ""}`;
    $("#pmTakeaway").textContent = paperTakeaway(p, lang) || T("pmDefaultTk", lang);
    $("#pmMetrics").innerHTML = `
      <div><span>${esc(T("pmTotalCites", lang))}</span><strong>${fmtNum(p.c)}</strong></div>
      <div><span>${esc(T("pmVel", lang))}</span><strong>${p.vel.toFixed(1)} ${esc(T("unitMo", lang))}</strong></div>
      <div><span>${esc(T("pmStars", lang))}</span><strong>${p.s > 0 ? fmtNum(p.s) : "—"}</strong></div>`;
    $("#pmActions").innerHTML = `
      ${p.u ? `<a class="btn-link primary" href="${esc(p.u)}" target="_blank" rel="noopener">${esc(T("pmRead", lang))}</a>` : ""}
      ${p.g ? `<a class="btn-link" href="https://github.com/${esc(p.g)}" target="_blank" rel="noopener">GitHub (${esc(p.g)}) ↗</a>` : ""}`;
    $("#paperModal").hidden = false;
  }

  function bindSeg(sel, prop, cb) {
    $(sel).addEventListener("click", (e) => {
      const btn = e.target.closest("button");
      if (!btn) return;
      const val = btn.dataset.mode || btn.dataset.scale || btn.dataset.metric || btn.dataset.win || btn.dataset.cohort;
      if (!val) return;
      state[prop] = val;
      $$(sel + " button").forEach((b) => b.classList.toggle("active", b === btn));
      cb();
    });
  }

  function initControls() {
    $$("[data-close-modal]").forEach((btn) => btn.addEventListener("click", () => { btn.closest(".modal-backdrop").hidden = true; }));
    $$(".modal-backdrop").forEach((bd) => bd.addEventListener("click", (e) => { if (e.target === bd) bd.hidden = true; }));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") $$(".modal-backdrop").forEach((bd) => { bd.hidden = true; });
      else if (e.key === "/" && document.activeElement.tagName !== "INPUT") {
        e.preventDefault();
        $("#lbSearch").scrollIntoView({ behavior: "smooth", block: "center" });
        setTimeout(() => $("#lbSearch").focus(), 180);
      }
    });
    $("#jumpSearch").addEventListener("click", () => {
      $("#lbSearch").scrollIntoView({ behavior: "smooth", block: "center" });
      setTimeout(() => $("#lbSearch").focus(), 180);
    });
    $("#openAgentGuide").addEventListener("click", () => {
      $("#changelogList").innerHTML = (DATA.changelog || []).slice(0, 6).map((c) => `<li><code>${esc(c.date)}</code> [${esc(c.action)}] ${esc(c.summary)}</li>`).join("");
      $("#agentModal").hidden = false;
    });

    bindSeg("#inflectionToggle", "inflectionMode", renderInflectionSection);
    bindSeg("#inflectionScaleToggle", "inflectionScale", renderInflectionSection);
    bindSeg("#momentumModeToggle", "momentumMode", renderMomentumSection);
    bindSeg("#piModeToggle", "piMode", renderMomentumSection);
    bindSeg("#jepaShiftToggle", "jepaShiftMode", renderJepaDeepSection);
    bindSeg("#orgModeToggle", "orgMode", renderAsymmetrySection);
    bindSeg("#frontierModeToggle", "frontierMode", renderAsymmetrySection);
    bindSeg("#metricToggle", "scatterMetric", renderExplorerScatter);
    bindSeg("#windowToggle", "scatterWin", renderExplorerScatter);
    bindSeg("#top10CohortToggle", "top10Cohort", renderTop10);
    bindSeg("#top10RankMode", "top10Mode", renderTop10);

    $("#scatterJepaFilter").addEventListener("click", (e) => {
      state.scatterJepaOnly = !state.scatterJepaOnly;
      e.currentTarget.setAttribute("aria-pressed", String(state.scatterJepaOnly));
      renderExplorerScatter();
    });
    $("#lbSearch").addEventListener("input", (e) => { state.lbQuery = e.target.value; state.lbPage = 1; renderLeaderboard(); });
    [["#chip2026", "lb2026"], ["#chipJepa", "lbJepa"], ["#chipCode", "lbCode"], ["#chipStrictRua", "lbStrictRua"], ["#chipFeatured", "lbFeatured"]].forEach(([sel, key]) => {
      $(sel).addEventListener("click", (e) => {
        state[key] = !state[key];
        e.currentTarget.setAttribute("aria-pressed", String(state[key]));
        state.lbPage = 1;
        renderLeaderboard();
      });
    });
    $$("#fullTable th.sortable").forEach((th) => {
      th.addEventListener("click", () => {
        state.lbAsc = state.lbSort === th.dataset.sort ? !state.lbAsc : false;
        state.lbSort = th.dataset.sort;
        renderLeaderboard();
      });
    });
    $("#prevPage").addEventListener("click", () => { if (state.lbPage > 1) { state.lbPage--; renderLeaderboard(); } });
    $("#nextPage").addEventListener("click", () => { state.lbPage++; renderLeaderboard(); });
    $("#exportCsvBtn").addEventListener("click", () => {
      const rows = getFilteredLeaderboard();
      const escCsv = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
      const lines = [["id", "title", "date", "venue", "org", "paradigms", "citations", "vel_per_mo", "stars", "cites_jepa", "url"].join(",")]
        .concat(rows.map((r) => [r.id, r.t, r.d, r.v, r.o, r.p.join("|"), r.c, r.vel, r.s, r.j, r.u].map(escCsv).join(",")));
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob(["\uFEFF" + lines.join("\n")], { type: "text/csv;charset=utf-8;" }));
      a.download = `eai_pulse_${state.topic.toLowerCase()}.csv`;
      a.click();
      URL.revokeObjectURL(a.href);
    });
    $$("[data-topic-jump]").forEach((el) => el.addEventListener("click", () => setTopic(el.dataset.topicJump)));
  }

  async function boot() {
    I18n().applyStatic(state.lang);
    initThemeAndLang();
    initControls();
    try {
      const [papers, trends, insights, reports, meta, changelog] = await Promise.all([
        fetch("./data/papers.json").then((r) => r.json()),
        fetch("./data/trends.json").then((r) => r.json()),
        fetch("./data/insights.json").then((r) => r.json()),
        fetch("./data/reports.json").then((r) => r.json()),
        fetch("./data/meta.json").then((r) => r.json()),
        fetch("./data/changelog.json").then((r) => r.json()).catch(() => []),
      ]);
      DATA.papers = papers;
      DATA.byId = new Map(papers.map((p) => [p.id, p]));
      DATA.trends = trends;
      DATA.insights = insights;
      DATA.reports = reports;
      DATA.meta = meta;
      DATA.changelog = changelog;

      const h = (window.location.hash || "").replace("#", "").toLowerCase();
      const map = { all: "all", vla: "VLA", wam: "WAM", jepa: "JEPA", rua: "RUA", pi: "PI" };
      state.topic = map[h] || "all";
      document.documentElement.setAttribute("data-topic", state.topic);
      renderAllSections();
    } catch (err) {
      $("#heroSub").textContent = T("fetchErr", state.lang);
      console.error(err);
    }
  }

  boot();
})();
