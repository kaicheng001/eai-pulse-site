/* Embodied AI Pulse 2026 — Deep Penetration, Asymmetry & Frontier Visualizers (EN-Default / Bilingual) */
(function () {
  "use strict";

  const U = window.EAICharts._util;
  const L = (v, lang) => window.EAII18n.L(v, lang);
  const { esc, fmtNum, placeEndLabels, placePointLabels, drawGridY, bindHover } = U;

  function renderJepaPenetration(svg, tip, wrap, trends, COLORS, lang = "en") {
    tip.hidden = true;
    const zh = lang === "zh";
    const pen = trends.jepa_penetration_half_year, hys = pen.half_years || [];
    const W = 520, H = 265, pad = { l: 42, r: 110, t: 20, b: 32 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
    const xOf = (i) => pad.l + (i / Math.max(1, hys.length - 1)) * pw;
    const yOf = (v) => pad.t + ph - (v / 42) * ph;

    let html = drawGridY([0, 10, 20, 30, 40], yOf, pad.l, W - pad.r, (v) => `${v}%`);
    const lines = [
      { key: "WAM", lbl: zh ? "WAM (全)" : "WAM (All)", col: COLORS.WAM },
      { key: "VLA", lbl: "VLA", col: COLORS.VLA },
      { key: "RUA_broad", lbl: "RUA Broad", col: COLORS.RUA },
      { key: "RUA_strict", lbl: "RUA Strict", col: COLORS.PI },
    ];
    const endItems = [];
    lines.forEach((ln) => {
      const trk = pen.tracks[ln.key];
      html += `<path d="${trk.series.map((s, i) => `${i === 0 ? "M" : "L"}${xOf(i).toFixed(1)},${yOf(s.pct).toFixed(1)}`).join(" ")}" fill="none" stroke="${ln.col}" stroke-width="2.5" stroke-linecap="round"/>`;
      if (ln.key === "WAM" || ln.key === "VLA") {
        html += `<path d="${trk.series.map((s, i) => `${i === 0 ? "M" : "L"}${xOf(i).toFixed(1)},${yOf(s.ext_pct).toFixed(1)}`).join(" ")}" fill="none" stroke="${ln.col}" stroke-width="1.5" stroke-dasharray="4 3" opacity="0.8"/>`;
      }
      const last = trk.series[trk.series.length - 1];
      html += `<circle cx="${xOf(hys.length - 1).toFixed(1)}" cy="${yOf(last.pct).toFixed(1)}" r="3.8" fill="${ln.col}"/>`;
      endItems.push({ col: ln.col, y: yOf(last.pct) + 4, txt: `${ln.lbl} ${last.pct.toFixed(1)}%` });
    });
    placeEndLabels(endItems, pad.t + 12, H - pad.b - 6, 14).forEach((lb) => {
      html += `<text class="svg-lbl" x="${W - pad.r + 7}" y="${lb.placedY.toFixed(1)}" style="font-size:10px;fill:${lb.col}">${esc(lb.txt)}</text>`;
    });
    hys.forEach((hy, i) => {
      html += `<text class="ax-txt" x="${xOf(i).toFixed(1)}" y="${H - 10}" text-anchor="middle">${hy.slice(2)}</text>`;
      html += `<rect class="jp-hit" data-i="${i}" x="${Math.max(pad.l, xOf(i) - pw / (hys.length * 2)).toFixed(1)}" y="${pad.t}" width="${(pw / hys.length).toFixed(1)}" height="${ph}" fill="transparent"/>`;
    });
    svg.innerHTML = html;
    bindHover(wrap, tip, svg.querySelectorAll(".jp-hit"), (el) => {
      const i = Number(el.dataset.i);
      return `<strong>${hys[i]} ${zh ? "对 JEPA 引用渗透率" : "JEPA Citation Penetration"}</strong>` + lines.map((ln) => {
        const s = pen.tracks[ln.key].series[i];
        return `<div class="tt-row"><span style="color:${ln.col};font-weight:700">${ln.lbl}</span><b>${s.pct}% (${zh ? "外部" : "ext."} ${s.ext_pct}% · ${s.citing}/${s.n})</b></div>`;
      }).join("");
    });
  }

  const SHORT_SHIFT = {
    "Gaussian / SIGReg / Collapse Theory": "Gaussian / SIGReg",
    "Video & Spatio-Temporal": "Video & Spatio-Temp",
    "Hierarchical / Multi-Scale": "Hierarchical / Scale",
    "Masked Patch Prediction": "Masked Patch Pred.",
    "ImageNet / Linear Probe": "ImageNet / Linear",
    "Brain / Medical / Bio": "Brain / Bio / Med",
    "Time Series & Graphs": "Time Series & Graph",
    "高斯 / SIGReg 防坍缩理论": "高斯 / SIGReg 理论",
  };

  function renderJepaShift(svg, tip, wrap, trends, mode, COLORS, lang = "en") {
    tip.hidden = true;
    const zh = lang === "zh", W = 520, H = 295;
    if (mode === "delta") {
      const rows = (trends.jepa_keyword_shift || []).slice().sort((a, b) => b.delta_pp - a.delta_pp);
      const pad = { l: 138, r: 50, t: 16, b: 28 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
      const xZero = pad.l + pw * 0.48, scale = (pw * 0.47) / 36, rh = ph / Math.max(1, rows.length);
      let html = `<line x1="${xZero.toFixed(1)}" y1="${pad.t}" x2="${xZero.toFixed(1)}" y2="${H - pad.b}" stroke="var(--ink3)" stroke-width="1"/>`;
      [-20, 0, 20, 35].forEach((v) => {
        const xx = (xZero + v * scale).toFixed(1);
        if (v !== 0) html += `<line class="grid-ln" x1="${xx}" y1="${pad.t}" x2="${xx}" y2="${H - pad.b}"/>`;
        html += `<text class="ax-txt" x="${xx}" y="${H - 8}" text-anchor="middle">${v > 0 ? "+" : ""}${v}pp</text>`;
      });
      rows.forEach((r, i) => {
        const cy = pad.t + (i + 0.5) * rh, bw = Math.abs(r.delta_pp) * scale, bx = r.delta_pp >= 0 ? xZero : xZero - bw, col = r.delta_pp >= 0 ? COLORS.JEPA : COLORS.PI;
        const lbl = L(r.topic_bi, lang) || r.topic;
        const shortLbl = SHORT_SHIFT[lbl] || lbl;
        html += `<text class="ax-txt" x="${pad.l - 8}" y="${(cy + 3).toFixed(1)}" text-anchor="end" style="fill:var(--ink2);font-size:9.4px">${esc(shortLbl)}</text>`;
        html += `<rect class="js-hit" data-i="${i}" x="${bx.toFixed(1)}" y="${(cy - 6).toFixed(1)}" width="${Math.max(2, bw).toFixed(1)}" height="12" rx="3" fill="${col}" fill-opacity="0.88" style="cursor:pointer"/>`;
        html += `<text class="svg-lbl" x="${(r.delta_pp >= 0 ? bx + bw + 5 : bx - 5).toFixed(1)}" y="${(cy + 3.5).toFixed(1)}" text-anchor="${r.delta_pp >= 0 ? "start" : "end"}" style="font-size:9.8px;fill:${col}">${r.delta_pp > 0 ? "+" : ""}${r.delta_pp}pp</text>`;
      });
      svg.innerHTML = html;
      bindHover(wrap, tip, svg.querySelectorAll(".js-hit"), (el) => {
        const r = rows[Number(el.dataset.i)];
        return `<strong>${esc(L(r.topic_bi, lang) || r.topic)}</strong><div class="tt-row"><span>${zh ? "早期 (22–25H1)" : "Early (22–25H1)"}</span><b>${r.early_pct}% (${r.early_count})</b></div><div class="tt-row"><span>${zh ? "2026 语料" : "2026 Late"}</span><b>${r.late_pct}% (${r.late_count})</b></div><div class="tt-row"><span>${zh ? "比重变化" : "Share Shift"}</span><b>${r.delta_pp > 0 ? "+" : ""}${r.delta_pp}pp</b></div>`;
      });
      return {
        title: zh ? "JEPA 研究重心迁移：具身崛起 vs ImageNet 退潮" : "JEPA Identity Flip: Robotics Rising vs ImageNet Fading",
        desc: zh ? "对比早期 (2022–2025-H1) 与 2026 语料：具身规划 +33.4pp、世界模型 +29.8pp，ImageNet 探测 -21.5pp" : "2022–2025-H1 vs 2026 late corpus: Robotics +33.4pp and World Models +29.8pp overtake ImageNet probing (-21.5pp).",
      };
    }

    const subMap = trends.jepa_subdomains_half_year || {}, hys = ["2024-H1", "2024-H2", "2025-H1", "2025-H2", "2026-H1", "2026-H2"];
    const doms = [
      ["Embodied AI / Robotics / VLA / WAM", "Embodied / Robot", "具身/VLA/WAM", COLORS.WAM],
      ["Video & General World Models", "Video / World", "视频与世界模型", COLORS.JEPA],
      ["Core Theory & Image SSL", "Core Theory", "理论与图像SSL", COLORS.VLA],
      ["Audio / Medical / Science", "Science / Bio", "科学/医疗/音频", "#60a5fa"],
      ["3D / Point Cloud / Graph", "3D / Graph", "3D/点云/图", COLORS.all],
      ["Multimodal / VLM / LLM", "Multimodal", "多模态/VLM", COLORS.RUA],
    ];
    const pad = { l: 40, r: 134, t: 20, b: 32 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
    const maxY = Math.max(50, ...hys.map((hy) => doms.reduce((s, d) => s + (subMap[hy]?.[d[0]] || 0), 0))) * 1.1;
    const bw = pw / hys.length, yOf = (v) => pad.t + ph - (v / maxY) * ph;

    let html = drawGridY([0, 150, 300, 450].filter((v) => v <= maxY), yOf, pad.l, W - pad.r), endItems = [];
    hys.forEach((hy, hi) => {
      let acc = 0, bx = pad.l + hi * bw + bw * 0.16, w0 = bw * 0.68;
      doms.forEach(([key, enLbl, zhLbl, col]) => {
        const val = subMap[hy]?.[key] || 0, y0 = yOf(acc), y1 = yOf(acc + val);
        if (val > 0) html += `<rect class="js-hit" data-hi="${hi}" x="${bx.toFixed(1)}" y="${y1.toFixed(1)}" width="${w0.toFixed(1)}" height="${Math.max(1, y0 - y1).toFixed(1)}" fill="${col}" fill-opacity="0.88" stroke="var(--surf)" stroke-width="0.6"/>`;
        if (hi === hys.length - 1) endItems.push({ col, y: (y0 + y1) / 2 + 4, txt: `${zh ? zhLbl : enLbl} ${val}` });
        acc += val;
      });
      html += `<text class="ax-txt" x="${(bx + w0 / 2).toFixed(1)}" y="${H - 10}" text-anchor="middle">${hy.slice(2)}</text>`;
      html += `<text class="svg-lbl" x="${(bx + w0 / 2).toFixed(1)}" y="${(yOf(acc) - 5).toFixed(1)}" text-anchor="middle" style="font-size:9.5px">${acc}</text>`;
    });
    placeEndLabels(endItems, pad.t + 12, H - pad.b - 6, 14).forEach((lb) => {
      html += `<text class="svg-lbl" x="${W - pad.r + 7}" y="${lb.placedY.toFixed(1)}" style="font-size:9.2px;fill:${lb.col}">${esc(lb.txt)}</text>`;
    });
    svg.innerHTML = html;
    bindHover(wrap, tip, svg.querySelectorAll(".js-hit"), (el) => {
      const hy = hys[Number(el.dataset.hi)];
      return `<strong>${hy} ${zh ? "JEPA 子领域构成" : "JEPA Subdomain Mix"}</strong>` + doms.map(([k, enLbl, zhLbl, col]) => `<div class="tt-row"><span style="color:${col};font-weight:700">${zh ? zhLbl : enLbl}</span><b>${subMap[hy]?.[k] || 0}</b></div>`).join("");
    });
    return {
      title: zh ? "JEPA 7 大应用子领域半年演变 (24H1–26H2)" : "JEPA Subdomain Half-Year Expansion (24H1–26H2)",
      desc: zh ? "具身机器人赛道从 2024 仅 1 篇暴涨至 2026-H2 半年 179 篇，正式反超纯视频与理论成为第一大子领域" : "Embodied AI surges from 1 paper in 2024 to 179 in 2026-H2, overtaking pure video and theory.",
    };
  }

  function renderOrgQuadrant(svg, tip, wrap, trends, mode, COLORS, lang = "en") {
    tip.hidden = true;
    const zh = lang === "zh", W = 520, H = 300;
    if (mode === "rua") {
      const list = trends.org_quadrant_rua || [], pad = { l: 48, r: 22, t: 24, b: 36 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
      const maxX = Math.max(65, ...list.map((d) => d.papers)), maxY = Math.max(190, ...list.map((d) => d.cpp)) * 1.1;
      const xOf = (v) => pad.l + (v / maxX) * pw, yOf = (v) => pad.t + ph - (v / maxY) * ph;
      let html = drawGridY([0, 50, 100, 150, 200].filter((v) => v <= maxY), yOf, pad.l, W - pad.r);
      [0, 15, 30, 45, 60].forEach((v) => {
        const xx = xOf(v).toFixed(1);
        html += `<line class="grid-ln" x1="${xx}" y1="${pad.t}" x2="${xx}" y2="${H - pad.b}"/><text class="ax-txt" x="${xx}" y="${H - 12}" text-anchor="middle">${v}${zh ? "篇" : ""}</text>`;
      });
      html += `<line x1="${xOf(29).toFixed(1)}" y1="${pad.t}" x2="${xOf(29).toFixed(1)}" y2="${H - pad.b}" stroke="var(--ink3)" stroke-dasharray="4 3" opacity="0.6"/>`;
      html += `<line x1="${pad.l}" y1="${yOf(59).toFixed(1)}" x2="${W - pad.r}" y2="${yOf(59).toFixed(1)}" stroke="var(--ink3)" stroke-dasharray="4 3" opacity="0.6"/>`;
      html += `<text class="ax-txt" x="${pad.l + 6}" y="${pad.t + 11}">${zh ? "高单篇影响 / 原创定义" : "High-Impact Pioneers"}</text><text class="ax-txt" x="${W - pad.r - 6}" y="${H - pad.b - 6}" text-anchor="end">${zh ? "高产集群 / 工程迭代" : "Volume Engines"}</text>`;

      const boxes = [], pts = [];
      list.forEach((d, i) => {
        const cx = xOf(d.papers), cy = yOf(d.cpp), col = d.region === "US" ? COLORS.VLA : COLORS.WAM, rad = Math.max(4.5, Math.min(13, Math.sqrt(d.cites) * 0.16));
        html += `<circle class="og-dot" data-i="${i}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rad.toFixed(1)}" fill="${col}" fill-opacity="0.78" stroke="var(--surf)" stroke-width="1.3" style="cursor:pointer"/>`;
        boxes.push({ x: cx - rad, y: cy + rad, w: rad * 2, h: rad * 2 });
        if (d.cpp > 40 || d.papers >= 31 || ["MIT", "UC Berkeley", "HKU"].includes(d.org)) pts.push({ cx, cy, col, text: `${d.org} (${Math.round(d.cpp)})` });
      });
      placePointLabels(pts, boxes, { l: pad.l + 2, r: W - pad.r - 2, t: pad.t + 4, b: H - pad.b - 2 }).forEach((lb) => {
        html += `<text class="svg-lbl" x="${lb.lx.toFixed(1)}" y="${lb.ly.toFixed(1)}" text-anchor="${lb.anchor}" style="font-size:9.8px;fill:${lb.col}">${esc(lb.text)}</text>`;
      });
      svg.innerHTML = html;
      bindHover(wrap, tip, svg.querySelectorAll(".og-dot"), (el) => {
        const d = list[Number(el.dataset.i)];
        return `<strong>${esc(d.org)} (${d.region})</strong><div class="tt-row"><span>${zh ? "RUA 发文量" : "RUA Papers"}</span><b>${d.papers}</b></div><div class="tt-row"><span>${zh ? "篇均被引" : "Cites / Paper"}</span><b>${d.cpp}</b></div><div class="tt-row"><span>${zh ? "累计 OpenAlex 被引" : "Total OA Cites"}</span><b>${fmtNum(d.cites)}</b></div>`;
      });
      return {
        title: zh ? "RUA 机构效率四象限：发文规模 × 篇均被引 (蓝=欧美 / 橙=亚太)" : "RUA Institutional Quadrant: Volume vs Impact (Blue=US / Gold=APAC)",
        desc: zh ? "NVIDIA (173.5/篇)、Stanford (139/篇)、CMU (125/篇) 占据『高单引定义区』，清华 (60篇)、上交 (40篇) 领跑产出密度" : "NVIDIA (173.5/paper), Stanford (139), and CMU (125) lead per-paper impact; Tsinghua (60) and SJTU (40) lead paper volume.",
        foot: zh ? "注：气泡面积 ∝ 累计被引。部分工业界最新预印本机构字段尚未在 OpenAlex 完成回填，北美实际影响力更高。" : "Note: Bubble area ∝ total citations. Late-2026 industry preprints experience OpenAlex affiliation backfill lag.",
      };
    }

    const rows = trends.geo_jepa_asymmetry || [], pad = { l: zh ? 92 : 108, r: 44, t: 22, b: 30 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
    const maxV = Math.max(300, ...rows.flatMap((r) => [r.creators, r.embodied_citers])) * 1.1, rh = ph / Math.max(1, rows.length), xOf = (v) => pad.l + (v / maxV) * pw;
    let html = [0, 100, 200, 300].map((v) => `<line class="grid-ln" x1="${xOf(v).toFixed(1)}" y1="${pad.t}" x2="${xOf(v).toFixed(1)}" y2="${H - pad.b}"/><text class="ax-txt" x="${xOf(v).toFixed(1)}" y="${H - 10}" text-anchor="middle">${v}${zh ? "篇" : ""}</text>`).join("");
    rows.forEach((r, i) => {
      const topY = pad.t + i * rh + 4, bh = Math.max(5, (rh - 10) / 2), wA = xOf(r.creators) - pad.l, wC = xOf(r.embodied_citers) - pad.l;
      html += `<text class="ax-txt" x="${pad.l - 7}" y="${(topY + rh * 0.42).toFixed(1)}" text-anchor="end" style="fill:var(--ink2);font-weight:600">${esc(L(r.country, lang))}</text>`;
      html += `<rect class="og-dot" data-i="${i}" x="${pad.l}" y="${topY.toFixed(1)}" width="${Math.max(2, wA).toFixed(1)}" height="${bh.toFixed(1)}" rx="2" fill="${COLORS.VLA}" opacity="0.88"/>`;
      html += `<rect class="og-dot" data-i="${i}" x="${pad.l}" y="${(topY + bh + 2).toFixed(1)}" width="${Math.max(2, wC).toFixed(1)}" height="${bh.toFixed(1)}" rx="2" fill="${COLORS.JEPA}" opacity="0.9"/>`;
      html += `<text class="ax-txt" x="${(pad.l + wA + 4).toFixed(1)}" y="${(topY + bh * 0.85).toFixed(1)}" style="font-size:9.2px;fill:${COLORS.VLA}">${r.creators}</text>`;
      html += `<text class="ax-txt" x="${(pad.l + wC + 4).toFixed(1)}" y="${(topY + bh * 1.9).toFixed(1)}" style="font-size:9.2px;fill:${COLORS.JEPA}">${r.embodied_citers}</text>`;
    });
    svg.innerHTML = html;
    bindHover(wrap, tip, svg.querySelectorAll(".og-dot"), (el) => {
      const r = rows[Number(el.dataset.i)];
      return `<strong>${esc(L(r.country, lang))} (${r.code})</strong><div class="tt-row"><span style="color:${COLORS.VLA}">${zh ? "JEPA 原创作者篇数" : "Core JEPA Creators"}</span><b>${r.creators}</b></div><div class="tt-row"><span style="color:${COLORS.JEPA}">${zh ? "具身采纳引用 JEPA" : "Embodied Adopters"}</span><b>${r.embodied_citers}</b></div>`;
    });
    return {
      title: zh ? "JEPA 国别结构剪刀差：蓝=原创作者国别 vs 绿=具身领域引用 JEPA" : "JEPA Geographic Scissor Gap: Blue=Creators vs Green=Embodied Adopters",
      desc: zh ? "美欧主导原始理论输出（美国 255 篇 vs 具身引用 100 篇），而中港新三地合计达 393 篇具身引用，成工程落地主力" : "US/EU lead foundational theory (US: 255 creators vs 100 embodied), while CN+HK+SG drive 393 embodied integrations.",
      foot: zh ? "具身领域引用 JEPA 机构 Top 5：清华 (80)、上交 (54)、港科大 (46)、北大 (39)、复旦 (32)。" : "Top embodied JEPA adopters: Tsinghua (80), SJTU (54), HKUST (46), PKU (39), Fudan (32).",
    };
  }

  function renderCapabilityFrontier(svg, tip, wrap, trends, COLORS, lang = "en") {
    tip.hidden = true;
    const zh = lang === "zh";
    const cf = trends.capability_latency_frontier, pts = cf.points || [], tz = cf.target_zone;
    const W = 520, H = 265, pad = { l: 46, r: 24, t: 22, b: 36 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
    const minLog = Math.log10(0.08), maxLog = Math.log10(75);
    const xOf = (hz) => pad.l + ((Math.log10(hz) - minLog) / (maxLog - minLog)) * pw;
    const yOf = (s) => pad.t + ph - ((s - 30) / 68) * ph;

    let html = drawGridY([35, 50, 65, 80, 95], yOf, pad.l, W - pad.r, (v) => `${v}%`);
    [0.1, 0.5, 2, 10, 50].forEach((hz) => {
      const xx = xOf(hz).toFixed(1);
      html += `<line class="grid-ln" x1="${xx}" y1="${pad.t}" x2="${xx}" y2="${H - pad.b}"/><text class="ax-txt" x="${xx}" y="${H - 12}" text-anchor="middle">${hz}Hz</text>`;
    });

    const tx0 = xOf(tz.hz_min), tx1 = xOf(tz.hz_max), ty0 = yOf(tz.succ_max), ty1 = yOf(tz.succ_min);
    html += `<rect x="${tx0.toFixed(1)}" y="${ty0.toFixed(1)}" width="${(tx1 - tx0).toFixed(1)}" height="${(ty1 - ty0).toFixed(1)}" rx="8" fill="color-mix(in srgb, ${COLORS.JEPA} 14%, transparent)" stroke="${COLORS.JEPA}" stroke-dasharray="4 3"/>`;
    html += `<text class="svg-lbl" x="${((tx0 + tx1) / 2).toFixed(1)}" y="${(ty0 + 16).toFixed(1)}" text-anchor="middle" style="font-size:9.5px;fill:${COLORS.JEPA}">${zh ? "2027 收敛目标区" : "2027 Converged Zone"}</text>`;
    html += `<text class="ax-txt" x="${((tx0 + tx1) / 2).toFixed(1)}" y="${(ty0 + 29).toFixed(1)}" text-anchor="middle" style="font-size:8.8px;fill:${COLORS.JEPA}">RUA + JEPA S1.5 + Flow S1</text>`;

    const boxes = [], lblInputs = [];
    pts.forEach((p, i) => {
      const cx = xOf(p.hz), cy = yOf(p.succ), col = COLORS[p.group] || COLORS.all;
      html += `<circle class="cf-dot" data-i="${i}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="6" fill="${col}" fill-opacity="0.9" stroke="var(--surf)" stroke-width="1.5" style="cursor:pointer"/>`;
      boxes.push({ x: cx - 7, y: cy + 7, w: 14, h: 14 });
      lblInputs.push({ cx, cy, col, text: `${p.name} (${p.succ}%)` });
    });
    placePointLabels(lblInputs, boxes, { l: pad.l + 2, r: W - pad.r - 2, t: pad.t + 4, b: H - pad.b - 2 }).forEach((lb) => {
      html += `<text class="svg-lbl" x="${lb.lx.toFixed(1)}" y="${lb.ly.toFixed(1)}" text-anchor="${lb.anchor}" style="font-size:9.8px;fill:${lb.col}">${esc(lb.text)}</text>`;
    });
    svg.innerHTML = html;
    bindHover(wrap, tip, svg.querySelectorAll(".cf-dot"), (el) => {
      const p = pts[Number(el.dataset.i)];
      return `<strong>${esc(p.name)} (${p.group} · ${esc(p.bench)})</strong><div class="tt-row"><span>${zh ? "零样本成功率" : "Zero-Shot Success"}</span><b>${p.succ}%</b></div><div class="tt-row"><span>${zh ? "实机控制频率" : "Control Frequency"}</span><b>${p.hz} Hz</b></div><div style="font-size:11px;color:var(--ink3);margin-top:3px">${esc(L(p.note, lang))}</div>`;
    });
  }

  Object.assign(window.EAICharts, {
    renderJepaPenetration,
    renderJepaShift,
    renderOrgQuadrant,
    renderCapabilityFrontier,
  });
})();
