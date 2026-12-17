/* Embodied AI Pulse 2026 — Macro & Momentum SVG Visualizers (EN-Default / Bilingual) */
(function () {
  "use strict";

  const I18N = () => window.EAII18n;
  const L = (v, lang) => I18N().L(v, lang);
  const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const fmtNum = (n) => Number(n || 0).toLocaleString("en-US");
  const fmtShort = (n) => (Math.abs(Number(n || 0)) >= 1000 ? (Number(n) / 1000).toFixed(Math.abs(Number(n)) >= 10000 ? 0 : 1) + "k" : String(Math.round(Number(n || 0))));

  function placeEndLabels(items, minY, maxY, minGap = 13.5) {
    const sorted = [...items].sort((a, b) => a.y - b.y);
    for (let i = 0; i < sorted.length; i++) {
      let y = Math.max(minY, Math.min(maxY, sorted[i].y));
      if (i > 0 && y - sorted[i - 1].placedY < minGap) y = sorted[i - 1].placedY + minGap;
      sorted[i].placedY = y;
    }
    if (sorted.length && sorted[sorted.length - 1].placedY > maxY) {
      let cur = maxY;
      for (let i = sorted.length - 1; i >= 0; i--) {
        sorted[i].placedY = Math.min(sorted[i].placedY, cur);
        cur = sorted[i].placedY - minGap;
      }
    }
    return sorted;
  }

  function placePointLabels(points, labelBoxes, bounds) {
    const placed = [];
    points.forEach((pt) => {
      const bw = pt.text.length * 6.3 + 12, bh = 14;
      const cands = [
        { lx: pt.cx + 9, ly: pt.cy + 4, anchor: "start" }, { lx: pt.cx - 9, ly: pt.cy + 4, anchor: "end" },
        { lx: pt.cx + 8, ly: pt.cy - 10, anchor: "start" }, { lx: pt.cx - 8, ly: pt.cy - 10, anchor: "end" },
        { lx: pt.cx + 8, ly: pt.cy + 16, anchor: "start" }, { lx: pt.cx - 8, ly: pt.cy + 16, anchor: "end" },
        { lx: pt.cx + 10, ly: pt.cy - 22, anchor: "start" }, { lx: pt.cx - 10, ly: pt.cy + 26, anchor: "end" },
      ];
      for (const c of cands) {
        const left = c.anchor === "start" ? c.lx : c.lx - bw, right = left + bw;
        if (left < bounds.l || right > bounds.r || c.ly - bh < bounds.t || c.ly > bounds.b) continue;
        if (!labelBoxes.some((b) => !(right + 3 < b.x || left - 3 > b.x + b.w || c.ly - bh - 2 > b.y || c.ly + 2 < b.y - b.h))) {
          labelBoxes.push({ x: left, y: c.ly, w: bw, h: bh });
          placed.push({ ...pt, ...c });
          break;
        }
      }
    });
    return placed;
  }

  function drawGridY(ticks, yOf, padL, xEnd, fmtFn = (v) => String(v)) {
    return ticks.map((v) => {
      const yy = yOf(v).toFixed(1);
      return `<line class="grid-ln" x1="${padL}" y1="${yy}" x2="${xEnd}" y2="${yy}"/><text class="ax-txt" x="${padL - 7}" y="${Number(yy) + 3}" text-anchor="end">${fmtFn(v)}</text>`;
    }).join("");
  }

  function bindHover(wrap, tip, targets, getHtml) {
    targets.forEach((el) => {
      el.addEventListener("mouseenter", () => {
        const content = getHtml(el);
        if (!content) return;
        tip.innerHTML = content;
        tip.hidden = false;
        const wRect = wrap.getBoundingClientRect(), eRect = el.getBoundingClientRect();
        let left = eRect.left - wRect.left + Math.min(20, eRect.width * 0.5) + 8;
        let top = eRect.top - wRect.top + 8;
        if (left + 260 > wRect.width) left = eRect.left - wRect.left - 255;
        if (top + 110 > wRect.height) top = Math.max(8, wRect.height - 125);
        tip.style.left = Math.max(6, left) + "px";
        tip.style.top = Math.max(6, top) + "px";
      });
      el.addEventListener("mouseleave", () => { tip.hidden = true; });
    });
  }

  function renderInflection(svg, tip, wrap, trends, state, COLORS) {
    tip.hidden = true;
    const lang = state.lang || "en", zh = lang === "zh";
    const tracks = ["VLA", "WAM", "JEPA", "RUA"], W = 960, H = 320, pad = { l: 52, r: 96, t: 30, b: 36 };
    const pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;

    if (state.inflectionMode === "share") {
      const rows = trends.paradigm_share_quarterly || [];
      const xOf = (i) => pad.l + (i / Math.max(1, rows.length - 1)) * pw;
      const yOf = (pct) => pad.t + ph - (pct / 100) * ph;
      let html = drawGridY([0, 25, 50, 75, 100], yOf, pad.l, W - pad.r, (v) => `${v}%`);
      let cum = rows.map(() => 0), midLabels = [];
      tracks.forEach((t) => {
        const upper = cum.map((b, i) => Math.min(100, b + (rows[i].shares[t] || 0)));
        const pts = rows.map((_, i) => `${xOf(i).toFixed(1)},${yOf(upper[i]).toFixed(1)}`).concat(rows.map((_, i) => `${xOf(i).toFixed(1)},${yOf(cum[i]).toFixed(1)}`).reverse());
        const op = state.topic === "all" || state.topic === t ? "0.84" : "0.3";
        html += `<polygon points="${pts.join(" ")}" fill="${COLORS[t]}" fill-opacity="${op}" stroke="var(--surf)" stroke-width="0.9"/>`;
        midLabels.push({ t, y: (yOf(cum[rows.length - 1]) + yOf(upper[rows.length - 1])) / 2 + 4, txt: `${t} ${rows[rows.length - 1].shares[t]}%` });
        cum = upper;
      });
      placeEndLabels(midLabels, pad.t + 12, H - pad.b - 8, 15).forEach((lb) => {
        html += `<text class="svg-lbl" x="${W - pad.r + 8}" y="${lb.placedY.toFixed(1)}" style="fill:${COLORS[lb.t]}">${esc(lb.txt)}</text>`;
      });
      const idxPeak = rows.findIndex((r) => r.quarter === "2025-Q4");
      if (idxPeak >= 0) {
        const px = xOf(idxPeak);
        html += `<line x1="${px.toFixed(1)}" y1="${pad.t}" x2="${px.toFixed(1)}" y2="${H - pad.b}" stroke="var(--ink)" stroke-dasharray="3 3" opacity="0.5"/>`;
        html += `<text class="svg-lbl" x="${px.toFixed(1)}" y="${pad.t - 8}" text-anchor="middle">${zh ? "25Q4 VLA 峰值" : "25Q4 VLA Peak"} ${rows[idxPeak].shares.VLA}%</text>`;
      }
      rows.forEach((r, i) => {
        if (i % 2 === 0 || i === rows.length - 1) html += `<text class="ax-txt" x="${xOf(i).toFixed(1)}" y="${H - 12}" text-anchor="middle">${r.quarter.slice(2)}</text>`;
        html += `<rect class="inf-hit" data-idx="${i}" x="${Math.max(pad.l, xOf(i) - pw / (rows.length * 2)).toFixed(1)}" y="${pad.t}" width="${(pw / rows.length).toFixed(1)}" height="${ph}" fill="transparent"/>`;
      });
      svg.innerHTML = html;
      bindHover(wrap, tip, svg.querySelectorAll(".inf-hit"), (el) => {
        const r = rows[Number(el.dataset.idx)];
        return `<strong>${esc(r.quarter)} ${zh ? "新增份额" : "New-Paper Share"} (${fmtNum(r.total)} ${zh ? "篇次" : "assignments"})</strong>` + tracks.map((t) => `<div class="tt-row"><span style="color:${COLORS[t]};font-weight:700">${t}</span><b>${r.shares[t]}% (${r.counts[t]}${zh ? "篇" : ""})</b></div>`).join("");
      });
      const pV = rows[idxPeak]?.shares.VLA, lV = rows[rows.length - 1]?.shares.VLA;
      return {
        title: zh ? "2024 Q1 – 2026 Q4 四大范式新增论文份额重构 (100% Stacked)" : "2024 Q1 – 2026 Q4 Paradigm New-Paper Share Compression (100% Stacked)",
        desc: zh ? `线性绝对值会被 VLA 遮蔽结构转向；份额视角直接暴露 VLA 从 25Q4 (${pV}%) 一年内降至 26Q4 (${lV}%) 的分流轨迹` : `Raw counts mask structural rotation; 100% share exposes VLA compressing from ${pV}% (25Q4) to ${lV}% (26Q4).`,
        note: zh ? "分母为该季度四大范式归属篇次之和（跨范式论文分别计入对应赛道份额）" : "Denominator equals total paradigm assignments per quarter (multi-track papers count toward each assigned paradigm).",
        legends: tracks.map((t) => ({ col: COLORS[t], lbl: t })),
      };
    }

    if (state.inflectionMode === "monthly") {
      const labels = trends.months_25_26 || [], series = trends.monthly_25_26 || {}, proj = trends.monthly_25_26_dec_projected || {};
      const isLog = state.inflectionScale === "log";
      const maxVal = Math.max(30, ...tracks.flatMap((t) => labels.map((l) => series[t]?.[l] || 0).concat([proj[t] || 0])));
      const yMax = isLog ? Math.log10(maxVal + 1) * 1.08 : maxVal * 1.12;
      const xOf = (i) => pad.l + (i / Math.max(1, labels.length - 1)) * pw;
      const yOf = (v) => pad.t + ph - ((isLog ? Math.log10(Math.max(0, v) + 1) : Math.max(0, v)) / Math.max(0.5, yMax)) * ph;

      let html = drawGridY((isLog ? [0, 3, 10, 30, 100, 300, 600] : [0, 150, 300, 450, 600]).filter((tv) => (isLog ? Math.log10(tv + 1) <= yMax : tv <= yMax)), yOf, pad.l, W - pad.r);
      (trends.milestones || []).forEach((ms, mi) => {
        const idx = labels.indexOf(ms.ym);
        if (idx < 0) return;
        const mx = xOf(idx), isLastMs = idx === labels.length - 1;
        const row = isLastMs || mi === 5 ? 0 : (mi === 6 ? 1 : mi % 2);
        const yOff = row === 0 ? pad.t - 8 : pad.t + 13;
        const anchor = isLastMs ? "end" : "middle", tx = isLastMs ? mx - 5 : mx;
        html += `<line x1="${mx.toFixed(1)}" y1="${pad.t}" x2="${mx.toFixed(1)}" y2="${H - pad.b}" stroke="var(--ink3)" stroke-dasharray="2 3" opacity="0.45"/><text class="svg-lbl" x="${tx.toFixed(1)}" y="${yOff}" text-anchor="${anchor}" style="font-size:9.5px;fill:${COLORS[ms.track] || "var(--ink2)"}">${esc(L(ms.label, lang))}</text>`;
      });

      const endItems = [];
      tracks.forEach((t) => {
        const col = COLORS[t], act = state.topic === "all" || state.topic === t, op = act ? "1" : "0.26", sw = act ? "2.5" : "1.5";
        const ptsSolid = labels.slice(0, -1).map((l, i) => [xOf(i), yOf(series[t]?.[l] || 0)]);
        const obsPt = [xOf(labels.length - 1), yOf(series[t]?.[labels[labels.length - 1]] || 0)];
        const projVal = proj[t] || 0, projPt = [xOf(labels.length - 1), yOf(projVal)];
        html += `<path d="${ptsSolid.concat([obsPt]).map((p, i) => `${i === 0 ? "M" : "L"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ")}" fill="none" stroke="${col}" stroke-width="${sw}" stroke-opacity="${op}" stroke-linejoin="round"/>`;
        const novPt = ptsSolid[ptsSolid.length - 1];
        html += `<line x1="${novPt[0].toFixed(1)}" y1="${novPt[1].toFixed(1)}" x2="${projPt[0].toFixed(1)}" y2="${projPt[1].toFixed(1)}" stroke="${col}" stroke-width="${sw}" stroke-dasharray="4 3" stroke-opacity="${op}"/>`;
        html += `<circle cx="${obsPt[0].toFixed(1)}" cy="${obsPt[1].toFixed(1)}" r="3.2" fill="${col}" opacity="${op}"/><circle cx="${projPt[0].toFixed(1)}" cy="${projPt[1].toFixed(1)}" r="3.6" fill="var(--surf)" stroke="${col}" stroke-width="2" opacity="${op}"/>`;
        endItems.push({ t, y: projPt[1] + 4, txt: `${t} ~${projVal}` });
      });
      placeEndLabels(endItems, pad.t + 22, H - pad.b - 6, 15).forEach((lb) => {
        html += `<text class="svg-lbl" x="${W - pad.r + 8}" y="${lb.placedY.toFixed(1)}" style="fill:${COLORS[lb.t]}">${esc(lb.txt)}</text>`;
      });
      labels.forEach((l, i) => {
        if (i % 3 === 0 || i === labels.length - 1) html += `<text class="ax-txt" x="${xOf(i).toFixed(1)}" y="${H - 12}" text-anchor="middle">${l.slice(2)}</text>`;
        html += `<rect class="inf-hit" data-idx="${i}" x="${Math.max(pad.l, xOf(i) - pw / (labels.length * 2)).toFixed(1)}" y="${pad.t}" width="${(pw / labels.length).toFixed(1)}" height="${ph}" fill="transparent"/>`;
      });
      svg.innerHTML = html;
      bindHover(wrap, tip, svg.querySelectorAll(".inf-hit"), (el) => {
        const ym = labels[Number(el.dataset.idx)], ms = (trends.milestones || []).find((m) => m.ym === ym), isDec = ym === "2026-12";
        return `<strong>${ym}${isDec ? (zh ? " (截止17日 + 折算全月)" : " (Dec 1–17 obs + run-rate)") : ""}</strong>` + (ms ? `<div style="color:var(--acc-ink);font-size:11px;margin-bottom:3px">★ ${esc(L(ms.label, lang))} · ${esc(L(ms.detail, lang))}</div>` : "") +
          tracks.map((t) => `<div class="tt-row"><span style="color:${COLORS[t]};font-weight:700">${t}</span><b>${series[t]?.[ym] || 0}${isDec ? " → ~" + (proj[t] || 0) : ""} ${zh ? "篇" : ""}</b></div>`).join("");
      });
      return {
        title: zh ? `2025.01 – 2026.12 月度爆发斜率与事件拐点 (${isLog ? "对数纵轴" : "线性纵轴"})` : `2025.01 – 2026.12 Monthly Volume & Inflection Shocks (${isLog ? "Log Y" : "Linear Y"})`,
        desc: zh ? "虚线末端为 2026-12 (17天观测×31/17) 日均折算全月斜率，消除半月截断导致的虚假回落假象" : "Dashed Dec tips annualize 17 observed days (×31/17) to avoid false mid-month cutoff dips.",
        note: zh ? "竖虚线标注：π₀.₅ (25-04)、V-JEPA 2 (25-06)、DreamZero (26-02)、Isola RUA (26-09)、π₁ (26-12)" : "Vertical markers: π₀.₅ (25-04), V-JEPA 2 (25-06), DreamZero (26-02), Isola RUA (26-09), π₁ (26-12)",
        legends: tracks.map((t) => ({ col: COLORS[t], lbl: t })),
      };
    }

    const qRows = (trends.paradigm_share_quarterly || []).slice(4);
    const maxAbs = Math.max(80, ...qRows.flatMap((r) => tracks.map((t) => Math.abs(r.qoq_delta[t] || 0))));
    const zeroY = pad.t + ph * 0.88, scaleH = (zeroY - pad.t) / (maxAbs * 1.12), grpW = pw / qRows.length, barW = (grpW * 0.72) / 4;
    let html = `<line x1="${pad.l}" y1="${zeroY.toFixed(1)}" x2="${W - pad.r}" y2="${zeroY.toFixed(1)}" stroke="var(--ink3)" stroke-width="1"/>`;
    html += drawGridY([0, 100, 200, 300, 400].filter((v) => v <= maxAbs * 1.05), (v) => zeroY - v * scaleH, pad.l, W - pad.r, (v) => `+${v}`);
    qRows.forEach((r, qi) => {
      const gx = pad.l + qi * grpW + grpW * 0.14;
      html += `<text class="ax-txt" x="${(pad.l + (qi + 0.5) * grpW).toFixed(1)}" y="${H - 12}" text-anchor="middle">${r.quarter.slice(2)}</text>`;
      tracks.forEach((t, ti) => {
        const dv = r.qoq_delta[t] || 0, bx = gx + ti * barW, bh = Math.abs(dv) * scaleH, by = dv >= 0 ? zeroY - bh : zeroY;
        const op = state.topic === "all" || state.topic === t ? "0.9" : "0.28";
        html += `<rect class="inf-hit" data-q="${qi}" x="${bx.toFixed(1)}" y="${by.toFixed(1)}" width="${Math.max(3, barW - 2).toFixed(1)}" height="${Math.max(1.5, bh).toFixed(1)}" rx="2" fill="${COLORS[t]}" fill-opacity="${op}"/>`;
        if (qi === qRows.length - 1) html += `<text class="svg-lbl" x="${(bx + barW / 2).toFixed(1)}" y="${(by - 5).toFixed(1)}" text-anchor="middle" style="font-size:9.5px;fill:${COLORS[t]}">+${dv}</text>`;
      });
    });
    svg.innerHTML = html;
    bindHover(wrap, tip, svg.querySelectorAll(".inf-hit"), (el) => {
      const r = qRows[Number(el.dataset.q)];
      return `<strong>${r.quarter} ${zh ? "环比净增论文" : "QoQ Net New Papers"}</strong>` + tracks.map((t) => `<div class="tt-row"><span style="color:${COLORS[t]};font-weight:700">${t}</span><b>${r.qoq_delta[t] >= 0 ? "+" : ""}${r.qoq_delta[t]}${zh ? " 篇" : ""}</b></div>`).join("");
    });
    return {
      title: zh ? "季度边际净增量 (QoQ Net New Papers · 25Q1–26Q4)" : "Quarterly Marginal Net Additions (QoQ · 25Q1–26Q4)",
      desc: zh ? "26Q4 单季 RUA 净增 +359 篇、WAM 净增 +260 篇，二者边际新增动能之和 (+619) 显著反超 VLA (+396)" : "In 26Q4, RUA (+359) and WAM (+260) combine for +619 net new papers—overtaking VLA (+396).",
      note: zh ? "柱高代表当季较上一季多发表的论文数量，反映资本与算力投入的边际流向" : "Bar height shows net additional papers over the prior quarter, tracking marginal research momentum.",
      legends: tracks.map((t) => ({ col: COLORS[t], lbl: t })),
    };
  }

  function renderMomentum(svg, tip, wrap, trends, state, COLORS) {
    tip.hidden = true;
    const lang = state.lang || "en", zh = lang === "zh", W = 580, H = 315;
    if (state.momentumMode === "accel") {
      const picked = (trends.citation_trajectories || []).slice(0, 10), yrs = ["y2023", "y2024", "y2025", "y2026"], yrLbls = ["2023", "2024", "2025 (÷12)", "2026 (÷11.55)"];
      const pad = { l: 52, r: 158, t: 22, b: 34 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
      const toM = (r, yk) => (r[yk] || 0) / (yk === "y2026" ? 11.55 : 12.0);
      const maxM = Math.max(50, ...picked.map((r) => Math.max(...yrs.map((y) => toM(r, y)))));
      const xOf = (i) => pad.l + (i / (yrs.length - 1)) * pw, yOf = (m) => pad.t + ph - (m / (maxM * 1.1)) * ph;

      let html = drawGridY([0, 100, 200, 300, 400].filter((v) => v <= maxM * 1.05), yOf, pad.l, W - pad.r, (v) => `${v}${zh ? "/月" : "/mo"}`);
      yrLbls.forEach((yl, i) => {
        html += `<line class="grid-ln" x1="${xOf(i).toFixed(1)}" y1="${pad.t}" x2="${xOf(i).toFixed(1)}" y2="${H - pad.b}" opacity="0.45"/><text class="ax-txt" x="${xOf(i).toFixed(1)}" y="${H - 12}" text-anchor="middle">${yl}</text>`;
      });
      const endItems = [];
      picked.forEach((r, idx) => {
        const col = COLORS[r.paradigm] || COLORS.all, match = state.topic === "all" || r.paradigm === state.topic;
        const op = match ? "0.95" : "0.22", sw = match ? (r.label === "I-JEPA" || r.label === "V-JEPA 2" ? "2.6" : "2.1") : "1.4";
        const startIdx = Math.max(0, r.pub_year - 2023);
        const pts = yrs.slice(startIdx).map((yk, off) => [xOf(startIdx + off), yOf(toM(r, yk))]);
        html += `<path class="mom-line" data-idx="${idx}" d="${pts.map((p, i) => `${i === 0 ? "M" : "L"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ")}" fill="none" stroke="${col}" stroke-width="${sw}" stroke-opacity="${op}" stroke-linecap="round" style="cursor:pointer"/>`;
        pts.forEach((p) => { html += `<circle class="mom-line" data-idx="${idx}" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3.4" fill="${col}" fill-opacity="${op}" style="cursor:pointer"/>`; });
        const shortLbl = r.label === "Diffusion Policy" ? "Diff. Policy" : (r.label === "NVIDIA Cosmos" ? "Cosmos" : r.label);
        const accelTxt = r.accel_x && r.pub_year <= 2024 ? ` (${Number(r.accel_x).toFixed(1)}×)` : "";
        endItems.push({ col, op, y: pts[pts.length - 1][1] + 4, txt: `${shortLbl} ${Math.round(r.m2026)}${accelTxt}` });
      });
      placeEndLabels(endItems, pad.t + 12, H - pad.b - 6, 16).forEach((lb) => {
        html += `<text class="svg-lbl" x="${W - pad.r + 7}" y="${lb.placedY.toFixed(1)}" style="font-size:9.5px;fill:${lb.col};opacity:${lb.op}">${esc(lb.txt)}</text>`;
      });
      svg.innerHTML = html;
      bindHover(wrap, tip, svg.querySelectorAll(".mom-line"), (el) => {
        const r = picked[Number(el.dataset.idx)], u = zh ? "/月" : "/mo";
        return `<strong>${esc(r.label)} (${r.pub_year} · ${r.paradigm})</strong><div class="tt-row"><span>${zh ? "2025 月均引流" : "2025 Monthly Rate"}</span><b>${r.m2025}${u} (${fmtNum(r.y2025)})</b></div><div class="tt-row"><span>${zh ? "2026 月均引流" : "2026 Monthly Rate"}</span><b>${r.m2026}${u} (${fmtNum(r.y2026)})</b></div>` + (r.accel_x ? `<div class="tt-row"><span>${zh ? "同比加速度" : "YoY Acceleration"}</span><b style="color:var(--acc-ink)">${r.accel_x}×</b></div>` : "");
      });
      return {
        title: zh ? "跨年引文加速度：2023–2026 年度折算月均流速" : "Multi-Year Citation Acceleration (2023–2026 Monthly Rate)",
        desc: zh ? "I-JEPA 第四年月均流速反超多数新模型达 146.9/月 (4.3×)；OpenVLA (404/月) 与 π₀ (339/月) 在 2026 年持续走峭" : "Foundational works re-accelerate rather than decay: I-JEPA reaches 146.9/mo in Year 4 (4.3×) while OpenVLA (404/mo) & π₀ (339/mo) climb.",
        foot: zh ? "口径提示：2023–2024 首发论文（I-JEPA 4.3×、OpenVLA 4.26×、π₀ 6.12×）2025 vs 2026 均为整年活跃期对比；2025 首发者 2025 分母含发布前空白月。" : "Note: 2023–2024 debuts (I-JEPA 4.3×, OpenVLA 4.26×, π₀ 6.12×) compare two full active years; 2025 debuts include pre-release months in 2025.",
      };
    }

    const rockets = trends.cohort_2026_rockets || [];
    const sub = state.topic === "all" ? rockets : rockets.filter((r) => r.p.includes(state.topic));
    const list = (sub.length >= 4 ? sub : rockets).slice(0, 11);
    const pad = { l: 192, r: 46, t: 18, b: 28 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
    const maxV = Math.max(20, ...list.map((r) => r.vel)) * 1.12, rowH = ph / Math.max(1, list.length);
    let html = "";
    [0, 30, 60, 90, 120].filter((v) => v <= maxV).forEach((v) => {
      const xx = (pad.l + (v / maxV) * pw).toFixed(1);
      html += `<line class="grid-ln" x1="${xx}" y1="${pad.t}" x2="${xx}" y2="${H - pad.b}"/><text class="ax-txt" x="${xx}" y="${H - 8}" text-anchor="middle">${v}${zh ? "/月" : "/mo"}</text>`;
    });
    list.forEach((r, i) => {
      const cy = pad.t + (i + 0.5) * rowH, col = COLORS[r.p[0]] || COLORS.all, x1 = pad.l + (r.vel / maxV) * pw;
      const short = r.t.split(":")[0].split("—")[0].trim().slice(0, 19);
      html += `<text class="ax-txt" x="${pad.l - 8}" y="${(cy + 3).toFixed(1)}" text-anchor="end" style="fill:var(--ink2);font-weight:600;font-size:9.4px">${esc(short)} (${r.d.slice(2, 7)})</text>`;
      html += `<line x1="${pad.l}" y1="${cy.toFixed(1)}" x2="${x1.toFixed(1)}" y2="${cy.toFixed(1)}" stroke="${col}" stroke-width="4" stroke-linecap="round" opacity="0.82"/>`;
      html += `<circle class="rk-dot" data-idx="${i}" cx="${x1.toFixed(1)}" cy="${cy.toFixed(1)}" r="5" fill="${col}" style="cursor:pointer"/><text class="svg-lbl" x="${(x1 + 8).toFixed(1)}" y="${(cy + 3.5).toFixed(1)}" style="font-size:10px;fill:${col}">${r.vel.toFixed(1)}</text>`;
    });
    svg.innerHTML = html;
    bindHover(wrap, tip, svg.querySelectorAll(".rk-dot"), (el) => {
      const r = list[Number(el.dataset.idx)];
      return `<strong>${esc(r.t)}</strong><div class="tt-row"><span>${esc(r.d)} · ${r.p.join("/")}</span><b>${r.vel}${zh ? "/月 (共 " : "/mo ("}${fmtNum(r.c)}${zh ? " 引)" : " cites)"}</b></div>`;
    });
    const lag = trends.citation_lag_example;
    return {
      title: zh ? "2026 同届火箭榜：按发龄归一化月均引用流速 Top 11" : "2026 Cohort Rockets: Age-Normalized Citation Velocity (Top 11)",
      desc: zh ? "同一出生年份下比拼真实传播斜率：DreamZero (108.6/月)、Fast-WAM、Cosmos 3、LeWorldModel 集体领跑" : "Controlling for publication year highlights true breakout velocity: DreamZero (108.6/mo), Fast-WAM, Cosmos 3 & LeWorldModel lead.",
      foot: lag ? (zh ? `<div class="lag-callout"><span><strong>引用滞后盲区：</strong>${esc(lag.title)} (${lag.date}) 当前 ${lag.c} 引</span><span>但已把物理视界推至 <strong>${esc(lag.horizon)}</strong></span></div>` : `<div class="lag-callout"><span><strong>Citation Lag Blindspot:</strong> ${esc(lag.title)} (${lag.date}) has ${lag.c} cites</span><span>yet scales horizon to <strong>${esc(lag.horizon)}</strong></span></div>`) : "",
    };
  }

  function renderPiMonthly(svg, tip, wrap, trends, mode, COLORS, lang = "en") {
    tip.hidden = true;
    const zh = lang === "zh", W = 460, H = 315, pad = { l: 42, r: 44, t: 24, b: 36 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
    if (mode === "monthly") {
      const d = trends.pi_monthly_citing, ms = d.months, cnts = d.exact_counts, cum = d.cum_series, proj = d.dec_projected || 963;
      const bw = pw / ms.length, yBar = (v) => pad.t + ph - (v / 1220) * ph, yCum = (v) => pad.t + ph - (v / 6900) * ph;
      let html = drawGridY([0, 300, 600, 900], yBar, pad.l, W - pad.r);
      ms.forEach((m, i) => {
        const bx = pad.l + i * bw + 1.5, w0 = Math.max(4, bw - 3), isLast = i === ms.length - 1, yy = yBar(cnts[i]);
        if (isLast) html += `<rect x="${bx.toFixed(1)}" y="${yBar(proj).toFixed(1)}" width="${w0.toFixed(1)}" height="${(pad.t + ph - yBar(proj)).toFixed(1)}" rx="2" fill="color-mix(in srgb, ${COLORS.PI} 24%, transparent)" stroke="${COLORS.PI}" stroke-dasharray="2 2"/>`;
        html += `<rect class="pi-hit" data-idx="${i}" x="${bx.toFixed(1)}" y="${yy.toFixed(1)}" width="${w0.toFixed(1)}" height="${(pad.t + ph - yy).toFixed(1)}" rx="2" fill="${COLORS.PI}" fill-opacity="${isLast ? "0.95" : "0.78"}" style="cursor:pointer"/>`;
        if ((i % 4 === 0 && i < ms.length - 2) || isLast) html += `<text class="ax-txt" x="${(bx + w0 / 2).toFixed(1)}" y="${H - 12}" text-anchor="middle">${m}</text>`;
      });
      html += `<path d="${cum.map((v, i) => `${i === 0 ? "M" : "L"}${(pad.l + (i + 0.5) * bw).toFixed(1)},${yCum(v).toFixed(1)}`).join(" ")}" fill="none" stroke="var(--ink)" stroke-width="2" stroke-linecap="round"/>`;
      html += `<text class="svg-lbl" x="${(pad.l + 22.0 * bw).toFixed(1)}" y="${(yBar(926) + 16).toFixed(1)}" text-anchor="end" style="font-size:10px;fill:${COLORS.PI}">${zh ? "926 峰值" : "Peak 926"}</text>`;
      html += `<text class="svg-lbl" x="${W - pad.r - 2}" y="${(pad.t - 6).toFixed(1)}" text-anchor="end" style="font-size:10px">${zh ? "累计 6,120 篇" : "Cum. 6,120"}</text>`;
      html += `<text class="svg-lbl" x="${W - pad.r}" y="${(yBar(proj) - 6).toFixed(1)}" text-anchor="end" style="font-size:9.5px;fill:${COLORS.PI}">${zh ? `~${proj} 折算` : `~${proj} proj.`}</text>`;
      svg.innerHTML = html;
      bindHover(wrap, tip, svg.querySelectorAll(".pi-hit"), (el) => {
        const i = Number(el.dataset.idx), m = ms[i], tag = L(d.milestones?.[m], lang);
        return `<strong>20${m} ${zh ? "PI 独立施引" : "PI Unique Citers"}</strong>` + (tag ? `<div style="color:${COLORS.PI};font-size:11px;margin-bottom:2px">★ ${esc(tag)}</div>` : "") +
          `<div class="tt-row"><span>${zh ? "当月精确施引" : "Monthly Exact Citers"}</span><b>${fmtNum(cnts[i])}${i === ms.length - 1 ? (zh ? " (17日) → ~" : " (17d) → ~") + proj : ""}</b></div><div class="tt-row"><span>${zh ? "累计独立施引" : "Cumulative Unique"}</span><b>${fmtNum(cum[i])}</b></div>`;
      });
      return {
        title: zh ? "Physical Intelligence 独立施引月度爆发" : "Physical Intelligence Unique Monthly Citers",
        desc: zh ? "26 个月从 2 篇/月冲至 926 篇峰值；26-12 前 17 天已获 528 篇（虚线顶 ~963 篇），累计 6,120 篇独立施引" : "26 months from 2/mo to a 926/mo peak; first 17 days of 26-12 hit 528 (~963 projected full-month), reaching 6,120 cumulative unique citers.",
        foot: zh ? "包含 OpenAlex 精确日期施引柱 + 累计独立施引曲线（中国学者占 46.2%）。" : "Exact OpenAlex dated citing bars + cumulative unique citers curve (China-affiliated citers: 46.2%).",
      };
    }

    const st = trends.pi_quarterly_stack, qs = st.quarters, keys = Object.keys(st.series);
    const cols = [COLORS.PI, "#f97316", COLORS.VLA, "#60a5fa", COLORS.JEPA, COLORS.all];
    const xOf = (i) => pad.l + (i / (qs.length - 1)) * pw, qTot = qs.map((_, qi) => keys.reduce((s, k) => s + st.series[k][qi], 0));
    const yOf = (v) => pad.t + ph - (v / (Math.max(...qTot) * 1.12)) * ph;
    let html = drawGridY([0, 1000, 2000, 3000], yOf, pad.l, W - pad.r, fmtShort), cum = qs.map(() => 0);
    keys.forEach((k, ki) => {
      const nxt = cum.map((b, qi) => b + st.series[k][qi]);
      const pts = qs.map((_, qi) => `${xOf(qi).toFixed(1)},${yOf(nxt[qi]).toFixed(1)}`).concat(qs.map((_, qi) => `${xOf(qi).toFixed(1)},${yOf(cum[qi]).toFixed(1)}`).reverse());
      html += `<polygon points="${pts.join(" ")}" fill="${cols[ki % cols.length]}" fill-opacity="0.82" stroke="var(--surf)" stroke-width="0.7"/>`;
      cum = nxt;
    });
    qs.forEach((q, qi) => {
      html += `<text class="ax-txt" x="${xOf(qi).toFixed(1)}" y="${H - 12}" text-anchor="middle">${q}</text>`;
      if (qi >= 4) html += `<text class="svg-lbl" x="${xOf(qi).toFixed(1)}" y="${(yOf(qTot[qi]) - 6).toFixed(1)}" text-anchor="middle" style="font-size:9.5px">${fmtNum(qTot[qi])}</text>`;
      html += `<rect class="pi-hit" data-qi="${qi}" x="${Math.max(pad.l, xOf(qi) - pw / (qs.length * 2)).toFixed(1)}" y="${pad.t}" width="${(pw / qs.length).toFixed(1)}" height="${ph}" fill="transparent"/>`;
    });
    svg.innerHTML = html;
    bindHover(wrap, tip, svg.querySelectorAll(".pi-hit"), (el) => {
      const qi = Number(el.dataset.qi);
      return `<strong>${qs[qi]} Top-6 ${zh ? "合计" : "Total"} ${fmtNum(qTot[qi])}</strong>` + keys.map((k, ki) => `<div class="tt-row"><span style="color:${cols[ki % cols.length]};font-weight:700">${esc(k)}</span><b>${fmtNum(st.series[k][qi])}</b></div>`).join("");
    });
    return {
      title: zh ? "PI Top-6 核心论文多引擎季度复利堆叠 (24Q4–26Q4)" : "PI Top-6 Core Papers Quarterly Compounding Stack (24Q4–26Q4)",
      desc: zh ? "π₀、π₀.₅、FAST、RTC、π*₀.₆、Hi Robot 形成技术栈共引飞轮，26Q4 单季联合贡献 3,462 次引用" : "π₀, π₀.₅, FAST, RTC, π*₀.₆, and Hi Robot compound together into 3,462 citations in 26Q4 alone.",
      foot: zh ? "栈内共引密度达 1.86 篇/文，单一论文爆红无法形成同等长期粘性。" : "Intra-stack co-citation density hits 1.86 PI papers per citing work—compounding ecosystem lock-in.",
    };
  }

  function renderScatter(svg, tip, wrap, papers, byId, state, COLORS, onOpenPaper) {
    tip.hidden = true;
    const lang = state.lang || "en", zh = lang === "zh";
    const metric = state.scatterMetric, win = state.scatterWin;
    let pool = state.topic === "all" ? papers : papers.filter((p) => p.p.includes(state.topic));
    if (state.scatterJepaOnly) pool = pool.filter((p) => p.j || p.p.includes("JEPA"));
    const minDate = win === "2026" ? "2026-01-01" : (state.topic === "JEPA" ? "2022-06-01" : "2024-01-01");
    pool = pool.filter((p) => p.d >= minDate && p.d <= "2026-12-20");

    const ranked = [...pool].sort((a, b) => (b[metric] - a[metric]) || (b.c - a.c) || b.d.localeCompare(a.d));
    const totalMatching = ranked.length, top10Ids = new Set(ranked.slice(0, 10).map((p) => p.id));
    let plotted = ranked.length > 1250 ? ranked.slice(0, 350).concat(ranked.slice(350).filter((_, i) => i % Math.ceil((ranked.length - 350) / 900) === 0)) : ranked;

    const W = 960, H = 340, pad = { l: 54, r: 24, t: 22, b: 36 }, pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
    const tMin = Date.parse(minDate), tMax = Date.parse("2026-12-20");
    const xOf = (dStr) => pad.l + ((Math.max(tMin, Math.min(tMax, Date.parse(dStr) || tMin)) - tMin) / Math.max(1, tMax - tMin)) * pw;
    const yMaxLog = Math.log10(Math.max(10, ...plotted.map((p) => Number(p[metric] || 0))) + 1) * 1.08;
    const yOf = (val) => pad.t + ph - (Math.log10(Math.max(0, Number(val || 0)) + 1) / Math.max(0.5, yMaxLog)) * ph;

    let html = drawGridY([0, 10, 50, 200, 1000, 5000].filter((v) => Math.log10(v + 1) <= yMaxLog), yOf, pad.l, W - pad.r, fmtShort);
    (win === "2026" ? ["2026-01-01", "2026-03-01", "2026-05-01", "2026-07-01", "2026-09-01", "2026-11-01", "2026-12-15"] : ["2024-01-01", "2024-07-01", "2025-01-01", "2025-07-01", "2026-01-01", "2026-07-01", "2026-12-15"]).forEach((ds) => {
      const xx = xOf(ds).toFixed(1);
      html += `<line class="grid-ln" x1="${xx}" y1="${pad.t}" x2="${xx}" y2="${H - pad.b}" opacity="0.45"/><text class="ax-txt" x="${xx}" y="${H - 12}" text-anchor="middle">${ds.slice(2, 7)}</text>`;
    });

    const accent = COLORS[state.topic], regulars = plotted.filter((p) => !top10Ids.has(p.id)).reverse(), leaders = plotted.filter((p) => top10Ids.has(p.id));
    regulars.forEach((p) => {
      html += `<circle class="sc-dot" data-pid="${esc(p.id)}" cx="${xOf(p.d).toFixed(1)}" cy="${yOf(p[metric]).toFixed(1)}" r="3.1" fill="${accent}" fill-opacity="0.42" ${p.j ? 'stroke="#00a888" stroke-width="1.2" stroke-opacity="0.75"' : ""}/>`;
    });
    const boxes = leaders.map((p) => ({ x: xOf(p.d) - 8, y: yOf(p[metric]) + 8, w: 16, h: 16 })), medals = ["#f2b33d", "#b9c3d0", "#d58a50"], lblPts = [];
    leaders.forEach((p, idx) => {
      const cx = xOf(p.d), cy = yOf(p[metric]);
      html += `<circle class="sc-dot" data-pid="${esc(p.id)}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${idx < 3 ? 6.6 : 5.2}" fill="${accent}" fill-opacity="0.96" ${idx < 3 ? `stroke="${medals[idx]}" stroke-width="2.2"` : 'stroke="#ffffff" stroke-width="1.4"'}/>`;
      if (idx < 6) lblPts.push({ cx, cy, col: "var(--ink)", text: `#${idx + 1} ${p.t.split(":")[0].split("—")[0].trim().slice(0, 18)}` });
    });
    placePointLabels(lblPts, boxes, { l: pad.l + 2, r: W - pad.r - 2, t: pad.t + 4, b: H - pad.b - 2 }).forEach((lb) => {
      html += `<text class="sc-label" x="${lb.lx.toFixed(1)}" y="${lb.ly.toFixed(1)}" text-anchor="${lb.anchor}">${esc(lb.text)}</text>`;
    });
    svg.innerHTML = html;
    bindHover(wrap, tip, svg.querySelectorAll(".sc-dot"), (el) => {
      const p = byId.get(el.dataset.pid);
      return p ? `<strong>${esc(p.t.slice(0, 74))}</strong><div class="tt-row"><span>${esc(p.o || p.v)}</span><span>${p.d}</span></div><div class="tt-row"><span>${zh ? "月均" : "Vel"}: <b>${p.vel}${zh ? "/月" : "/mo"}</b></span><span>${zh ? "被引" : "Cites"}: <b>${fmtNum(p.c)}</b></span><span>★: <b>${fmtNum(p.s)}</b></span></div>` : "";
    });
    svg.querySelectorAll(".sc-dot").forEach((el) => el.addEventListener("click", () => { const p = byId.get(el.dataset.pid); if (p) onOpenPaper(p); }));
    return { plottedLen: plotted.length, totalMatching };
  }

  window.EAICharts = {
    _util: { esc, fmtNum, fmtShort, placeEndLabels, placePointLabels, drawGridY, bindHover },
    renderInflection,
    renderMomentum,
    renderPiMonthly,
    renderScatter,
  };
})();
