/* Key figures panel for the Statewide overview page.
   Numbers are computed from the published court-statistics spreadsheets, so they update with the data.
   Wording lives in KF_TEXT below; edit it there. */
const KF_TEXT = {
  heading: "The War on Disabilities: Indiana's return to involuntary interventions",
  hero: (pct, y0, y1, a, b) => `Mental health case filings in Tippecanoe County rose ${pct}% from ${y0} to ${y1} (${a} to ${b}).`,
  tile1: (pct, y0, y1, a, b) => `Indiana statewide, ${y0}–${y1} (${a} to ${b})`,
  tile2: (r0, r1, n, y0, y1) => `Tippecanoe's rank among ${n} counties in filings per resident, ${y0} to ${y1}`,
  chartTitle: 'Mental health case filings per 100,000 residents',
  source: 'Source: Indiana Office of Court Services trial court statistics (mental health, "MH", case type). The latest year is provisional.',
  // Timeline shown under the chart. Each entry: when, name (short label shown when hovering its chart marker),
  //   text (full description), and a source: either
  //   doc: '<end of a dataset file name>' (links to that record in the site's viewer), or url: 'https://...',
  //   plus src (link text) and, for a PDF, an optional page: N to open it at that page. For several sources use sources: [{ doc or url, src }, ...]
  //   Each entry is also numbered and marked on the chart, placed by its 'when' date. Add at: 'YYYY-MM-DD'
  //   to place it somewhere else (a year-only 'when' is placed at mid-year).
  timelineHeading: 'Timeline',
  timeline: [
    { when: '2012', at: '2012-02', name: "Springstone opens Sycamore Springs", text: "Springstone, a Louisville, Ky., behavioral health chain founded in 2010, opens Sycamore Springs, a freestanding psychiatric hospital on Lafayette's east side, offering inpatient, partial hospitalization and intensive outpatient programs. CMS ownership records list Springstone as owner from Nov. 1, 2011.",
      sources: [{ url: 'https://drugfreetippecanoe.blogspot.com/2012/02/new-psychiatric-hospital-fills-local.html', src: 'Journal & Courier, Jan. 31, 2012 (reposted)' }, { doc: 'CCN154059_Sycamore_Springs_Llc_CMS_Ownership_Records_2026-12-04.csv', src: 'CMS ownership records' }] },
    { when: 'April 2015', at: '2015-04', name: "Jane Doe v. Heatherly, Sycamore Springs filed", text: "A former patient sues a Sycamore Springs therapist and the hospital in Tippecanoe Superior Court (79D01-1504-CT-000034), alleging the therapist entered into a sexual relationship with her while she was his patient, beginning in April 2013, and that the hospital was negligent in hiring, training and supervising him. An amended complaint in September 2016 adds Springstone as a defendant. Springstone settled the case out of court in 2017.",
      sources: [{ doc: 'Jane_Doe_v_Heatherly_Sycamore_Springs_79D01-1504-CT-000034/01_Original_Complaint.pdf', src: 'Complaint' }, { doc: 'Jane_Doe_v_Heatherly_Sycamore_Springs_79D01-1504-CT-000034/Amended_Complaint_2016.pdf', src: 'Amended complaint' }, { doc: '14_Stipulation_of_Dismissal_with_Prejudice_2017.pdf', src: 'Stipulation of dismissal' }, { doc: '15_Court_order_approving_dismissal_2018.pdf', src: 'Court order' }] },
    { when: 'Feb. 1, 2018', name: "Indiana Medicaid SUD waiver", text: "Indiana Medicaid's substance use disorder (SUD) waiver takes effect, allowing Medicaid to pay psychiatric hospitals for short-term substance use treatment for adults.",
      url: 'https://www.in.gov/medicaid/providers/clinical-services/substance-use-disorder-treatment', src: 'Indiana Medicaid' },
    { when: 'Feb. 19–22, 2018', name: "Federal validation survey of Sycamore Springs", text: 'Federal validation survey of Sycamore Springs following Joint Commission accreditation finds two condition-level deficiencies (physical environment; psychiatric medical records). This is the last full, routine federal survey of the hospital to date.',
      doc: 'SycamoreSprings_2018-02-22_0NDQ11_standard.pdf', src: 'CMS-2567' },
    { when: '2019', name: "Franciscan Health psych unit closes", text: "Franciscan Health Lafayette's 14-bed psychiatric unit closes (14 beds reported in 2018; none from 2019 on).",
      doc: 'Hospital_Service_Reports_psych_beds_Arnett_Franciscan.csv', src: 'Indiana hospital service reports' },
    { when: 'Jan. 1, 2020', name: "Indiana Medicaid SMI waiver", text: "Indiana Medicaid's serious mental illness (SMI) waiver takes effect (approved Dec. 20, 2019), allowing Medicaid to pay freestanding psychiatric hospitals for short-term adult inpatient stays.",
      url: 'https://secure.in.gov/medicaid/providers/files/bulletins/BT202003.pdf', src: 'Indiana Medicaid bulletin BT202003' },
    { when: 'Feb. 2022', name: "Springstone shuts down Alpine Health", text: 'Sycamore Springs closes its outpatient Alpine Health Clinic, used by about 3,000 Tippecanoe County residents, saying it will refocus on inpatient treatment.',
      url: 'https://www.wlfi.com/community/alpine-health-clinic-is-closing-its-doors-in-february/article_1c6af96c-74ab-11ec-a2da-0b7b8c0ee77a.html', src: 'WLFI' },
    { when: 'Feb. 7, 2023', name: "Lifepoint (Apollo) acquires Springstone", text: "Lifepoint Health, owned by private equity firm Apollo Global Management, acquires majority ownership of Springstone, Sycamore Springs' parent chain.",
      url: 'https://www.lifepointhealth.net/news/2023/02/07/lifepoint-health-acquires-majority-ownership-interest-in-springstone', src: 'Lifepoint Health' },
    { when: '2024', at: '2024-02-14', name: "Multiple condition-level citations at Sycamore Springs", text: 'Multiple condition-level citations at Sycamore Springs in federal complaint surveys: failing to keep patients free from abuse (Feb. 14), overcrowding, and compliance with federal, state and local laws (May 6).',
      sources: [{ doc: 'SycamoreSprings_2024-02-14_GPXV11_complaint.pdf', src: 'CMS-2567, Feb. 14' }, { doc: 'SycamoreSprings_2024-05-06_QYJO11_complaint.pdf', src: 'CMS-2567, May 6' }] },
    { when: 'By May 2024', at: '2024-05', name: "Sycamore Springs–IU Health Arnett direct admission", text: "Tippecanoe County's Sequential Intercept Mapping report, from a May 2024 county workshop and published January 2025, says Sycamore Springs has set up a direct admission process with the IU Health Arnett emergency department to shorten wait times. The report gives no start date.",
      doc: 'Tippecanoe_County_SIM_Report_Jan2025.pdf', page: 11, src: 'Tippecanoe County SIM report, p. 11' },
    { when: 'July 1, 2024', name: "HEA 1216", text: 'Indiana HEA 1216 takes effect: the physician attestation on an emergency detention application allows secondhand reports - "information given to" a physician, nurse practitioner, or physician assistant, not only on an examination.',
      doc: '15b_HEA_1216_2024_enrolled_act_emergency_detention_application.pdf', src: 'HEA 1216 (2024)' },
  ],
  // Marked dates on the chart: { date: 'YYYY-MM-DD', label: '...' }
  annotations: [
    // lines: shown on wide screens; short: used when there's no room (phones)
  ],
};

// Fractional year for a timeline entry (used to place its marker on the chart)
function kfYear(t) {
  const M = { jan: 0, feb: 1, mar: 2, apr: 3, may: 4, jun: 5, jul: 6, aug: 7, sep: 8, oct: 9, nov: 10, dec: 11 };
  let y, m = 6, d = 1;
  const a = /^(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?/.exec(t.at || '');
  if (a) { y = +a[1]; m = a[2] ? a[2] - 1 : 6; d = a[3] ? +a[3] : 1; }
  else {
    const w = t.when || '', yy = /(\d{4})/.exec(w), mm = /\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*(\d{1,2})?/i.exec(w);
    if (!yy) return NaN; y = +yy[1]; if (mm) { m = M[mm[1].toLowerCase()]; d = mm[2] ? +mm[2] : 1; }
  }
  return y + (m + (d - 1) / 31) / 12;
}

async function renderKeyFigures(el, site) {
  const rec = name => { for (const c of site.context.categories) for (const r of c.records) if ((r.source_path || '').endsWith(name)) return r; return null; };
  const recAny = name => { for (const g of [site.context, ...site.facilities]) for (const c of g.categories) for (const r of c.records) if ((r.source_path || '').endsWith(name)) return r; return null; };
  const rTI = rec('MH_case_filings_Tippecanoe_vs_Indiana_2010-2025.csv'), rPC = rec('MH_case_filings_per_100k_residents_by_county_2010-2025.csv');
  if (!rTI || !rPC) return;
  const [ti, pc] = await Promise.all([rTI, rPC].map(r => fetch(r.file).then(x => x.ok ? x.text() : '').then(parseCSV)));
  const h = ti[0], rows = ti.slice(1).filter(r => r.length > 3 && r[0]);
  const col = n => h.indexOf(n);
  // per-100k rates: Tippecanoe row and the INDIANA TOTAL row of the per-100k spreadsheet
  const ph0 = pc[0], prow0 = pc.slice(1).filter(r => r[0]);
  const rate = (name, y) => { const r = prow0.find(x => x[0] === name), i = ph0.findIndex(c => c.startsWith(String(y))); return r && i > 0 ? parseFloat(r[i]) : NaN; };
  const D = rows.map(r => { const y = +r[col('Year')]; return { y, t: +r[col('Tippecanoe_MH_filings')], s: +r[col('Indiana_MH_filings')],
    ti: rate('Tippecanoe', y), si: rate('INDIANA TOTAL', y) }; }).filter(d => d.y && !isNaN(d.ti) && !isNaN(d.si));
  if (!D.length) return;
  const first = D[0], last = D[D.length - 1], base = D.find(d => d.y === 2018) || first;
  const fmt = n => n.toLocaleString('en-US'), pct = (a, b) => Math.round((b / a - 1) * 100);
  // county rank per 100k residents
  const ph = pc[0], prow = pc.slice(1).filter(r => r[0] && !/total/i.test(r[0]));   // counties only
  const yi = y => ph.findIndex(c => c.startsWith(String(y)));
  const rank = y => { const i = yi(y); const v = prow.map(r => [parseFloat(r[i]), r[0]]).filter(x => !isNaN(x[0])).sort((a, b) => b[0] - a[0]); return [v.findIndex(x => x[1] === 'Tippecanoe') + 1, v.length]; };
  const [r0, n] = rank(base.y), [r1] = rank(last.y);
  const ord = k => k + ((k % 100 >= 11 && k % 100 <= 13) ? 'th' : ({ 1: 'st', 2: 'nd', 3: 'rd' }[k % 10] || 'th'));

  el.innerHTML = `
    <h2>${KF_TEXT.heading}</h2>
    <div class="kf-grid">
      <div class="kf-hero"><div class="kf-hero-v">+${pct(base.t, last.t)}%</div><div class="kf-hero-l">${KF_TEXT.hero(pct(base.t, last.t), base.y, last.y, fmt(base.t), fmt(last.t))}</div></div>
      <div class="kf-tile"><div class="kf-v">+${pct(first.s, last.s)}%</div><div class="kf-l">${KF_TEXT.tile1(pct(first.s, last.s), first.y, last.y, fmt(first.s), fmt(last.s))}</div></div>
      <div class="kf-tile"><div class="kf-v">${ord(r0)} &rarr; ${ord(r1)}</div><div class="kf-l">${KF_TEXT.tile2(r0, r1, n, base.y, last.y)}</div></div>
    </div>
    <figure class="kf-chart"><figcaption>${KF_TEXT.chartTitle}</figcaption>
      <div class="kf-legend"><span><i style="background:#c62828"></i>Tippecanoe County</span><span><i style="background:#222222"></i>Indiana</span></div>
      <div class="kf-plot" tabindex="0" aria-label="${KF_TEXT.chartTitle}. Use arrow keys to step through years."></div>
      <p class="meta">${KF_TEXT.source} <a href="${viewHref(rTI)}">View the data as a table</a>.</p>
    </figure>
    ${(KF_TEXT.timeline || []).length ? `<div class="kf-tl"><h3 class="cathead">${KF_TEXT.timelineHeading}</h3><ol>${KF_TEXT.timeline.map((t, i) => {
      const link = x => { const r = x.doc ? recAny(x.doc) : null, href = r ? viewHref(r, x.page) : x.url;
        return href ? `<a href="${esc(href)}"${r ? '' : ' target="_blank" rel="noopener"'}>${esc(x.src || 'Source')}${r ? '' : ' &#8599;'}</a>` : ''; };
      const links = (t.sources || [t]).map(link).filter(Boolean).join(' &middot; ');
      return `<li data-ev="${i}"><span class="kf-tl-num" aria-hidden="true">${i + 1}</span><span class="kf-tl-d">${esc(t.when)}</span><span class="kf-tl-item kf-tl-t" tabindex="-1">${esc(t.text)}${links ? ' ' + links : ''}</span></li>`; }).join('')}</ol></div>` : ''}`;
  const plot = el.querySelector('.kf-plot');
  drawKF(plot, D);
  // hovering a timeline entry highlights its marker on the chart
  el.querySelectorAll('.kf-tl li').forEach(li => {
    const on = v => { const g = plot.querySelector(`.kf-ev[data-ev="${li.dataset.ev}"]`); if (g) g.classList.toggle('on', v); };
    li.addEventListener('mouseenter', () => on(true)); li.addEventListener('mouseleave', () => on(false));
    li.addEventListener('focusin', () => on(true)); li.addEventListener('focusout', () => on(false));
  });
  let rt; window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => drawKF(plot, D), 150); });
}

function drawKF(box, D) {
  const W = Math.round(Math.max(340, Math.min(720, box.clientWidth || 720))), m = { l: 40, r: 112, t: 14, b: 30 };
  const x0 = D[0].y, x1 = D[D.length - 1].y;
  // timeline markers: numbered circles in rows under the axis, stacked when they would overlap
  const EV = (KF_TEXT.timeline || []).map((t, i) => ({ t, i, fy: kfYear(t) })).filter(e => e.fy >= x0 && e.fy <= x1 + 1);
  const rowEnd = [];
  EV.forEach(e => { e.px = m.l + (Math.min(e.fy, x1) - x0) / (x1 - x0) * (W - m.l - m.r); let r = rowEnd.findIndex(x => e.px - x >= 19); if (r < 0) { r = rowEnd.length; rowEnd.push(0); } rowEnd[r] = e.px; e.row = r; });
  const evH = EV.length ? 10 + rowEnd.length * 19 : 0;
  const H = (W < 520 ? 240 : 300) + evH; m.b += evH;
  const maxV = Math.max(...D.map(d => Math.max(d.ti, d.si)));
  const yMax = Math.ceil(maxV / 100) * 100;
  const X = y => m.l + (y - x0) / (x1 - x0) * (W - m.l - m.r), Y = v => m.t + (1 - v / yMax) * (H - m.t - m.b);
  const ticks = []; for (let v = 0; v <= yMax; v += 100) ticks.push(v);
  const xt = D.filter(d => d.y % 5 === 0).map(d => d.y);
  const path = k => D.map((d, i) => `${i ? 'L' : 'M'}${X(d.y).toFixed(1)},${Y(d[k]).toFixed(1)}`).join('');
  const L = D[D.length - 1];
  const S = [{ k: 'ti', c: '#c62828', n: 'Tippecanoe' }, { k: 'si', c: '#222222', n: 'Indiana' }];
  // keep end labels apart
  let ly = S.map(s => Y(L[s.k])); if (Math.abs(ly[0] - ly[1]) < 16) { const mid = (ly[0] + ly[1]) / 2, up = ly[0] < ly[1] ? 0 : 1; ly[up] = mid - 9; ly[1 - up] = mid + 9; }
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" class="kf-svg">
    ${ticks.map(v => `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(v)}" y2="${Y(v)}" class="kf-grid-l"/><text x="${m.l - 8}" y="${Y(v) + 4}" class="kf-ax" text-anchor="end">${v}</text>`).join('')}
    ${xt.map(y => `<text x="${X(y)}" y="${H - evH - 8}" class="kf-ax" text-anchor="middle">${y}</text>`).join('')}
    ${EV.map(e => { const cy = H - evH + 18 + e.row * 19; return `<g class="kf-ev" data-ev="${e.i}" tabindex="-1"><line x1="${e.px}" x2="${e.px}" y1="${m.t}" y2="${cy - 9}" class="kf-ev-l"/><circle cx="${e.px}" cy="${cy}" r="8.5" class="kf-ev-c"/><text x="${e.px}" y="${cy + 3.5}" text-anchor="middle" class="kf-ev-t">${e.i + 1}</text></g>`; }).join('')}
    ${(KF_TEXT.annotations || []).map(a => { const d = new Date(a.date + 'T12:00:00'); const fy = d.getFullYear() + (d - new Date(d.getFullYear(), 0, 1)) / 31536e6;
        if (fy < x0 || fy > x1) return ''; const ax = X(fy), roomR = (W - m.r) - ax - 8, roomL = ax - m.l - 8;
        const wid = ls => Math.max(...ls.map(t => t.length)) * 6.3;
        let ls = a.lines || [a.label], side = 'r';
        if (wid(ls) > roomR) { if (wid(ls) <= roomL) side = 'l'; else { ls = a.short || ls; side = wid(ls) <= roomR ? 'r' : 'l'; } }
        const tx = side === 'r' ? ax + 6 : ax - 6, anc = side === 'r' ? 'start' : 'end';
        return `<line x1="${ax}" x2="${ax}" y1="${m.t}" y2="${H - m.b}" class="kf-ann"/><text y="${m.t + 12}" text-anchor="${anc}" class="kf-ann-t">${ls.map((t, i) => `<tspan x="${tx}" dy="${i ? 14 : 0}">${esc(t)}</tspan>`).join('')}</text>`; }).join('')}
    ${S.map(s => `<path d="${path(s.k)}" fill="none" stroke="${s.c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`).join('')}
    ${S.map((s, i) => `<circle cx="${X(L.y)}" cy="${Y(L[s.k])}" r="4.5" fill="${s.c}" stroke="#fff" stroke-width="2"/><text x="${X(L.y) + 10}" y="${ly[i] + 4}" class="kf-end">${s.n} ${Math.round(L[s.k])}</text>`).join('')}
    <line class="kf-x" y1="${m.t}" y2="${H - m.b}" x1="-10" x2="-10"/>
    ${S.map(s => `<circle class="kf-dot" r="4.5" fill="${s.c}" stroke="#fff" stroke-width="2" cx="-10" cy="-10"/>`).join('')}
    <rect x="${m.l}" y="${m.t}" width="${W - m.l - m.r}" height="${H - m.t - m.b}" fill="transparent" class="kf-hit"/>
  </svg><div class="kf-tip" hidden></div>`;
  const svg = box.querySelector('svg'), tip = box.querySelector('.kf-tip'), xl = box.querySelector('.kf-x'), dots = box.querySelectorAll('.kf-dot');
  let cur = -1;
  const show = i => {
    cur = i; const d = D[i], px = X(d.y);
    xl.setAttribute('x1', px); xl.setAttribute('x2', px);
    S.forEach((s, j) => { dots[j].setAttribute('cx', px); dots[j].setAttribute('cy', Y(d[s.k])); });
    tip.hidden = false; tip.textContent = '';
    const hd = document.createElement('div'); hd.className = 'kf-tip-h'; hd.textContent = d.y + (i === D.length - 1 ? ' (provisional)' : ''); tip.appendChild(hd);
    [['Tippecanoe', '#c62828', d.t, d.ti], ['Indiana', '#222222', d.s, d.si]].forEach(([n, c, v, ix]) => {
      const row = document.createElement('div'); row.className = 'kf-tip-r';
      const key = document.createElement('i'); key.style.background = c;
      const b = document.createElement('b'); b.textContent = v.toLocaleString('en-US') + ' filings';
      const sp = document.createElement('span'); sp.textContent = ` ${n} · ${Math.round(ix)} per 100,000`;
      row.append(key, b, sp); tip.appendChild(row);
    });
    const r = svg.getBoundingClientRect(), bx = box.getBoundingClientRect(), sx = r.width / W;
    let left = r.left - bx.left + px * sx + 12; if (left + 200 > bx.width) left = r.left - bx.left + px * sx - 212;
    tip.style.left = Math.max(0, left) + 'px'; tip.style.top = '8px';
  };
  const hide = () => { tip.hidden = true; xl.setAttribute('x1', -10); xl.setAttribute('x2', -10); dots.forEach(d => { d.setAttribute('cx', -10); }); cur = -1; };
  const evTip = g => {
    const t = KF_TEXT.timeline[+g.dataset.ev]; hide(); g.classList.add('on');
    tip.hidden = false; tip.textContent = '';
    const hd = document.createElement('div'); hd.className = 'kf-tip-h'; hd.textContent = `${+g.dataset.ev + 1}. ${t.when}`; tip.appendChild(hd);
    const nm = document.createElement('div'); nm.textContent = t.name || t.text; tip.appendChild(nm);
    const c = g.querySelector('circle').getBoundingClientRect(), bx = box.getBoundingClientRect();
    let left = c.left - bx.left + 16; if (left + 220 > bx.width) left = c.left - bx.left - 226;
    tip.style.left = Math.max(0, left) + 'px';
    const sr = svg.getBoundingClientRect(), band = sr.top - bx.top + (H - evH - 22) * sr.height / H;
    tip.style.top = Math.max(0, band - tip.offsetHeight) + 'px';
  };
  svg.querySelectorAll('.kf-ev').forEach(g => g.addEventListener('click', () => {
    const li = document.querySelector(`.kf-tl li[data-ev="${g.dataset.ev}"] .kf-tl-item`); if (li) { li.scrollIntoView({ block: 'center', behavior: 'smooth' }); const row = li.closest('li'); row.classList.add('flash'); setTimeout(() => row.classList.remove('flash'), 1600); }
  }));
  svg.addEventListener('pointermove', e => {
    svg.querySelectorAll('.kf-ev.on').forEach(g => g.classList.remove('on'));
    const g = e.target.closest && e.target.closest('.kf-ev'); if (g) { evTip(g); return; }
    const r = svg.getBoundingClientRect(), vx = (e.clientX - r.left) * W / r.width;
    if ((e.clientY - r.top) * W / r.width > H - evH) { hide(); return; }
    let best = 0; D.forEach((d, i) => { if (Math.abs(X(d.y) - vx) < Math.abs(X(D[best].y) - vx)) best = i; }); show(best);
  });
  svg.addEventListener('pointerleave', () => { hide(); svg.querySelectorAll('.kf-ev.on').forEach(g => g.classList.remove('on')); });
  box.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); show(Math.min(D.length - 1, Math.max(0, (cur < 0 ? D.length - 1 : cur) + (e.key === 'ArrowRight' ? 1 : -1)))); }
    if (e.key === 'Escape') hide();
  });
  box.addEventListener('blur', hide);
}
