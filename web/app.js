/* CO₂-eq-Intensität im Schweizer Stromverbrauchsmix – static web version.
 * Everything shown here is precomputed by the Python pipeline (python -m tracer.pipeline web) into data/*.json.
 * No token, no tracing and no server code run in the browser. */
"use strict";

const TABS = ["intro", "overview", "explorer", "imports", "origin", "patterns", "marginal", "scenario", "factors",
              "method", "refs", "repro"];
// Navigation groups: left pane on wide screens, wrapping rows on small screens.
const NAV = [{ label: null, tabs: ["intro"] },
             { label: "nav_m1", tabs: ["overview", "explorer", "imports", "origin", "patterns"] },
             { label: "nav_m2", tabs: ["marginal"] },
             { label: "nav_sc", tabs: ["scenario"] },
             { label: "nav_methods", tabs: ["factors", "method", "refs", "repro"], methods: true }];
const METHOD_TABS = NAV[4].tabs;
const HEAD = { overview: "head_pool", explorer: "head_pool", imports: "head_pool", origin: "head_pool", patterns: "head_pool",
               scenario: "head_pool", marginal: "head_marg" };
const TAB_KEY = t_ => "tab_" + t_;
const SETS = ["lifecycle", "direct"];
const LINE = { lifecycle: "solid", direct: "dash" };
// Hues derived from the hydrosuisse palette, checked for colour-vision separation; navy marks the main measure.
const NAVY = "#00335D", TEAL = "#007896", MINT = "#B9E0D9";
const PALETTE = ["#1F5E96", "#E08A2E", "#3E9E72", "#7C5BB0", "#19A7CC", "#B8A520", "#C4577A", "#8A9AA6"];
const MEASURE_COLOR = { cons: NAVY, prod: "#3E9E72", marg: "#19A7CC", stat: "#E08A2E" };
const SEQ = [[0, "#E3F2EF"], [0.5, "#3F9BB8"], [1, NAVY]];
const LOGO = (dark = true, size = 38) => `<svg width="${size}" height="${size}" viewBox="0 0 46 46" aria-hidden="true">` +
  `<path d="M6 34 C 14 34, 16 12, 23 12 S 32 30, 40 30" fill="none" stroke="${dark ? MINT : TEAL}" stroke-width="2.4"/>` +
  `<circle cx="6" cy="34" r="4.5" fill="#63BC94"/><circle cx="23" cy="12" r="4.5" fill="#19BADE"/>` +
  `<circle cx="40" cy="30" r="4.5" fill="${dark ? "#fff" : NAVY}"/></svg>`;
const SEASON_MONTHS = { all: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], winter: [10, 11, 12, 1, 2, 3], summer: [4, 5, 6, 7, 8, 9] };
const LOCALE = { de: "de-CH", fr: "fr-CH", en: "en-GB" };
const UNIT = { de: ["g CO₂-eq/kWh", "kt CO₂-eq"], fr: ["g CO₂-éq./kWh", "kt CO₂-éq."], en: ["g CO₂-eq/kWh", "kt CO₂-eq"] };

const state = { lang: "de", tab: "intro", years: new Set(), season: "all", step: 1,
                sc: { twh: 2, disp: "price", rep: "imports", red: "merit" }, ex: { start: null, span: 7, by: "origin" } };
const cache = {};
let I18N = null, META = null;

// ------------------------------------------------------------------ helpers
async function getJSON(name) {
  if (!cache[name]) cache[name] = fetch("data/" + name).then(r => { if (!r.ok) throw new Error(name); return r.json(); });
  return cache[name];
}
function rows(col) {           // column-oriented -> array of objects
  const keys = Object.keys(col).filter(k => Array.isArray(col[k]));
  const n = keys.length ? col[keys[0]].length : 0;
  const out = new Array(n);
  for (let i = 0; i < n; i++) { const r = {}; for (const k of keys) r[k] = col[k][i]; out[i] = r; }
  return out;
}
function t(key, p = {}) {
  const e = I18N.S[key];
  let s = e ? (e[state.lang] ?? e.de) : key;
  for (const [k, v] of Object.entries(p)) s = s.split("{" + k + "}").join(v);
  return s;
}
const tc = (tab, k) => (I18N[tab][state.lang] || {})[k] ?? k;
const country = z => z === "OTHER" ? t("other") : tc("COUNTRY", z);
const GU = () => UNIT[state.lang][0], KT = () => UNIT[state.lang][1];
function num(x, d = 0) {
  if (x === null || x === undefined || !isFinite(x)) return "–";
  return new Intl.NumberFormat(LOCALE[state.lang], { minimumFractionDigits: d, maximumFractionDigits: d }).format(x);
}
const pct = (x, d = 0) => (x === null || !isFinite(x)) ? "–" : num(100 * x, d) + " %";
function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") e.className = v; else if (k === "html") e.innerHTML = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v);
  }
  for (const c of kids.flat()) if (c !== null && c !== undefined) e.append(c.nodeType ? c : document.createTextNode(c));
  return e;
}
function md(text) {
  const d = el("div", { class: "md", html: marked.parse(text) });
  if (window.renderMathInElement) renderMathInElement(d, { delimiters: [{ left: "$", right: "$", display: false }],
                                                         throwOnError: false });
  return d;
}
const h2 = s => el("h2", {}, s), h3 = s => el("h3", {}, s), cap = s => el("p", { class: "caption" }, s);
function kpi(label, value, sub, good = false) {
  const i = String(value).indexOf(" "), big = i > 0 ? String(value).slice(0, i) : value, unit = i > 0 ? String(value).slice(i + 1) : "";
  return el("div", { class: "kpi" }, el("div", { class: "lab" }, label),
            el("div", { class: "val" }, big, unit ? el("span", { class: "unit" }, " " + unit) : null),
            sub ? el("div", { class: "sub" + (good ? " good" : "") }, sub) : null);
}
function table(head, body, { scroll = false, txtCols = [] } = {}) {
  const tb = el("table", { class: "t" }, el("thead", {}, el("tr", {}, head.map((h, i) => el("th", txtCols.includes(i) ? { class: "txt" } : {}, h)))),
                el("tbody", {}, body.map(r => el("tr", {}, r.map((c, i) => el("td", txtCols.includes(i) ? { class: "txt" } : {}, c))))));
  return scroll ? el("div", { class: "scroll" }, tb) : tb;
}
function chart(data, layout, height = 380, extra = {}) {
  const d = el("div", { class: "chart", style: `height:${height}px` });
  const sep = { de: ".'", fr: ", ", en: ".," }[state.lang];
  const lay = Object.assign({ template: "plotly_white", height, margin: { l: 60, r: 10, t: 30, b: 40 },
    hovermode: "x unified", legend: { orientation: "h", y: -0.15, yanchor: "top", x: 0 }, font: { size: 13,
    family: getComputedStyle(document.body).fontFamily }, separators: sep, paper_bgcolor: "#fff", plot_bgcolor: "#fff",
    xaxis: { showgrid: false }, yaxis: { gridcolor: "#ececec", zeroline: false } }, layout);
  requestAnimationFrame(() => Plotly.newPlot(d, data, lay, Object.assign({ displayModeBar: false, responsive: true }, extra)));
  const fig = el("figure", { class: "fig" }, d);
  const dl = el("span", { class: "dl" }, t("dl_label") + ": ",
    ...["png", "svg", "pdf"].flatMap((f, i) => [i ? " · " : "", el("button", { class: "link", onclick: e => exportChart(d, f, e.target) }, f.toUpperCase())]));
  fig.append(el("figcaption", {}, dl));        // the source line goes into the downloaded files only
  return fig;
}

// ---------------------------------------------------------------------------- source line and chart download
const SRC_URL = { entsoe: "https://transparency.entsoe.eu/",
                  swissgrid: "https://www.swissgrid.ch/de/home/operation/grid-data/generation.html",
                  lic: "https://creativecommons.org/licenses/by-sa/4.0/" };
const pageURL = () => location.origin + location.pathname;
function sourceLine(html) {
  const a = (href, txt) => html ? `<a href="${href}" target="_blank" rel="noopener">${txt}</a>` : `<a href="${href}">${txt}</a>`;
  return t("src_line", { app: a(pageURL(), t("src_app")), entsoe: a(SRC_URL.entsoe, "ENTSO-E"),
    swissgrid: a(SRC_URL.swissgrid, "Swissgrid"), factors: a(`${pageURL()}?lang=${state.lang}&tab=factors`, t("src_factors")),
    lic: a(SRC_URL.lic + "deed." + state.lang, "CC BY-SA 4.0") });
}
function chartTitle(gd) {
  // nearest heading above the chart, plus the page heading (method, years, season)
  const own = gd.layout && gd.layout.title && gd.layout.title.text;
  let h = null, n = gd.closest("figure");
  for (let p = n; p && !h; p = p.parentElement) {
    for (let q = p.previousElementSibling; q && !h; q = q.previousElementSibling)
      if (/^H[23]$/.test(q.tagName)) h = q.textContent; else if (q.querySelector) { const hs = q.querySelectorAll("h2, h3"); if (hs.length) h = hs[hs.length - 1].textContent; }
    if (p.id === "main") break;
  }
  const page = document.querySelector("h2.page");
  const main = [h, own].filter(Boolean).join(" · ") || (page ? page.textContent : "");
  const sub = page && page.textContent !== main ? page.textContent : "";
  return { main, sub };
}
const loadScript = src => new Promise((ok, fail) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = fail; document.head.append(s); });
async function fontB64(url) {
  const buf = new Uint8Array(await (await fetch(url)).arrayBuffer()); let s = "";
  for (let i = 0; i < buf.length; i += 0x8000) s += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  return btoa(s);
}
// Computer Modern has no subscript-two glyph: exports write CO<sub>2</sub> instead of CO₂.
// (The PDF converter cannot shift text down, so the PDF gets a plain CO2.)
const subTwo = (v, pdf) => JSON.parse(JSON.stringify(v).replace(/₂/g, pdf ? "2" : "<sub>2</sub>"));
let fontCss = null;
async function embeddedFonts() {      // @font-face rules with the fonts inline, so SVG and PNG keep Computer Modern
  return fontCss ||= (await Promise.all([["cmu-serif-500-roman", 400, "normal"], ["cmu-serif-700-roman", 700, "normal"]].map(
    async ([f, w, st]) => `@font-face{font-family:'CMU Serif';font-weight:${w};font-style:${st};src:url(data:font/woff2;base64,${await fontB64(`fonts/${f}.woff2`)}) format('woff2');}`))).join("");
}
const withFonts = (svg, css) => svg.replace(/(<svg[^>]*>)/, `$1<defs><style>${css}</style></defs>`);
function svgToPng(svg, w, h) {
  return new Promise((ok, fail) => {
    const img = new Image(), url = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
    img.onload = () => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d");
      g.fillStyle = "#fff"; g.fillRect(0, 0, w, h); g.drawImage(img, 0, 0, w, h); URL.revokeObjectURL(url);
      c.toBlob(b => ok(URL.createObjectURL(b)), "image/png"); };
    img.onerror = fail; img.src = url;
  });
}
let pdfReady = null;
function loadPdf() {
  return pdfReady ||= (async () => {
    await loadScript("vendor/pdf/jspdf.umd.min.js"); await loadScript("vendor/pdf/svg2pdf.umd.min.js");
    return { normal: await fontB64("vendor/pdf/cmu-serif-500.ttf"), bold: await fontB64("vendor/pdf/cmu-serif-700.ttf") };
  })();
}
function save(href, name) { const a = document.createElement("a"); a.href = href; a.download = name; document.body.append(a); a.click(); a.remove(); }
async function exportChart(gd, fmt, btn) {
  const W = 1600, H = 900, k = 1.55;             // always 16:9; fonts and margins scaled to the larger canvas
  const old = btn.textContent; btn.textContent = t("dl_busy"); btn.disabled = true;
  const box = el("div", { style: `position:fixed;left:-20000px;top:0;width:${W}px;height:${H}px` }); document.body.append(box);
  try {
    const lay = JSON.parse(JSON.stringify(gd.layout)), m = lay.margin || {};
    const { main, sub } = chartTitle(gd);
    const legendBelow = lay.showlegend !== false && lay.legend && lay.legend.orientation === "h";
    Object.assign(lay, { width: W, height: H, autosize: false,
      font: Object.assign({}, lay.font, { size: Math.round(((lay.font || {}).size || 13) * k), family: "CMU Serif, serif" }),
      title: { text: sub ? `${main}<br><span style="font-size:${Math.round(16 * k)}px;color:#5f7488">${sub}</span>` : main,
               x: 0.012, xanchor: "left", y: 0.975, yanchor: "top", font: { size: Math.round(19 * k), color: NAVY } },
      margin: { l: Math.max(70, (m.l || 0) * k), r: Math.max(30, (m.r || 0) * k), t: sub ? 125 : 95,
                b: Math.max(40, (m.b || 0) * k) + (legendBelow ? 95 : 60) } });
    lay.annotations = (lay.annotations || []).concat([{ xref: "paper", yref: "paper", x: 0, xanchor: "left", y: 0, yanchor: "bottom",
      yshift: -(lay.margin.b - 14), showarrow: false, align: "left", text: sourceLine(false),
      font: { size: Math.round(10.5 * k), color: "#5f7488" } }]);
    if (lay.geo) lay.geo.domain = { x: [0, 1], y: [0, 1] };
    await Plotly.newPlot(box, subTwo(gd.data, fmt === "pdf"), subTwo(lay, fmt === "pdf"), { staticPlot: true });
    // a long legend below the plot must not run into the source line
    for (let i = 0; i < 3; i++) {
      const leg = box.querySelector("g.legend"); if (!leg || !legendBelow) break;
      const over = leg.getBoundingClientRect().bottom - box.getBoundingClientRect().top - (H - 48);
      if (over <= 1) break;
      lay.margin.b += Math.ceil(over); const ai = lay.annotations.length - 1;
      await Plotly.relayout(box, { "margin.b": lay.margin.b, [`annotations[${ai}].yshift`]: -(lay.margin.b - 14) });
    }
    await document.fonts.ready;
    const name = `co2-tracer_${state.tab}_${(main || "chart").replace(/₂/g, "2").toLowerCase().replace(/[^a-z0-9äöüéèà]+/g, "-").replace(/^-|-$/g, "").slice(0, 60)}`;
    const url = await Plotly.toImage(box, { format: "svg", width: W, height: H });
    const svgText = decodeURIComponent(url.slice(url.indexOf(",") + 1));
    if (fmt === "png") save(await svgToPng(withFonts(svgText, await embeddedFonts()), W * 1.5, H * 1.5), name + ".png");
    else {
      if (fmt === "svg") save(URL.createObjectURL(new Blob([withFonts(svgText, await embeddedFonts())], { type: "image/svg+xml" })), name + ".svg");
      else {
        const f = await loadPdf();
        const doc = new window.jspdf.jsPDF({ orientation: "landscape", unit: "pt", format: [W * 0.75, H * 0.75] });
        doc.addFileToVFS("cmu-500.ttf", f.normal); doc.addFont("cmu-500.ttf", "CMU Serif", "normal");
        doc.addFileToVFS("cmu-700.ttf", f.bold); doc.addFont("cmu-700.ttf", "CMU Serif", "bold");
        const svgEl = new DOMParser().parseFromString(svgText, "image/svg+xml").documentElement;
        const holder = el("div", { style: "position:fixed;left:-20000px;top:0" }); holder.append(svgEl); document.body.append(holder);
        // svg2pdf drops text inside links: note where each link is, unwrap it, and add the link areas to the PDF
        const r0 = svgEl.getBoundingClientRect(), sx = W * 0.75 / r0.width, sy = H * 0.75 / r0.height, links = [];
        for (const a of [...svgEl.querySelectorAll("a")]) {
          const r = a.getBoundingClientRect(), href = a.getAttribute("href") || a.getAttribute("xlink:href");
          if (href && r.width) links.push([(r.left - r0.left) * sx, (r.top - r0.top) * sy, r.width * sx, r.height * sy, href]);
          a.replaceWith(...a.childNodes);
        }
        await doc.svg(svgEl, { x: 0, y: 0, width: W * 0.75, height: H * 0.75 });
        for (const [x, y, w, h, href] of links) doc.link(x, y, w, h, { url: href });
        holder.remove();
        doc.setProperties({ title: main, subject: sub, creator: "hydrosuisse CO2-tracer", keywords: "CC BY-SA 4.0" });
        save(URL.createObjectURL(doc.output("blob")), name + ".pdf");
      }
    }
  } catch (e) { console.error(e); alert("Export: " + e.message); }
  finally { Plotly.purge(box); box.remove(); btn.textContent = old; btn.disabled = false; }
}
const setLabel = s => t("set_" + s), short = s => t("short_" + s);
const monthsShort = () => t("months").split(",");
const isWinter = m => m >= 10 || m <= 3;
const winterKey = (y, m) => m >= 10 ? y : y - 1;
const winterLabel = k => `${k}/${String(k + 1).slice(2)}`;
function selected(rs, season = state.season) {
  const ms = new Set(SEASON_MONTHS[season]);
  return rs.filter(r => state.years.has(r.year) && ms.has(r.month));
}
function sum(rs) {
  const a = {};
  for (const r of rs) for (const [k, v] of Object.entries(r)) if (typeof v === "number") a[k] = (a[k] || 0) + v;
  return a;
}
function ratios(a) {
  for (const s of SETS) {
    a["int_cons__" + s] = a.D > 0 ? a["em_cons__" + s] / a.D : null;
    a["int_prod__" + s] = a.prod > 0 ? a["em_prod__" + s] / a.prod : null;
    a["int_marg__" + s] = a.T > 0 ? a["em_marg__" + s] / a.T : null;
    a["int_stat__" + s] = a.T > 0 ? a["em_stat__" + s] / a.T : null;
  }
  return a;
}
const monthDate = r => `${r.year}-${String(r.month).padStart(2, "0")}-01`;
function byMonth(rs) { return [...rs].sort((a, b) => a.year - b.year || a.month - b.month).map(r => ratios({ ...r })); }

// ------------------------------------------------------------------ page frame
function setLang(l) {
  state.lang = l; document.documentElement.lang = l; frame(); render(); syncURL();
}
function syncURL() {
  const u = new URL(location.href);
  u.searchParams.set("lang", state.lang); u.searchParams.set("tab", state.tab);
  history.replaceState(null, "", u);
}
function go(tab) { state.tab = tab; frame(); render(); syncURL(); window.scrollTo(0, 0); }
function yearsLabel(ys = [...state.years].sort((p, q) => p - q)) {
  const parts = []; let i = 0;
  while (i < ys.length) { let j = i; while (j + 1 < ys.length && ys[j + 1] === ys[j] + 1) j++;
    parts.push(j > i ? `${ys[i]}–${ys[j]}` : String(ys[i])); i = j + 1; }
  return parts.join(", ");
}
function navInto(box, mobile) {
  box.innerHTML = "";
  for (const g of NAV) {
    const grp = el("div", { class: "grp" + (g.methods ? " methods" : "") });
    if (g.label) grp.append(el("div", { class: "glab" }, t(g.label)));
    for (const k of g.tabs) grp.append(el("button", { class: (k === state.tab ? "on" : "") + (g.methods ? " desk" : ""),
      "aria-current": k === state.tab ? "page" : "false", onclick: () => go(k) }, t(TAB_KEY(k))));
    // small screens: one entry for the whole method section, its four parts become sub-tabs on the page
    if (g.methods) grp.append(el("button", { class: "mob" + (METHOD_TABS.includes(state.tab) ? " on" : ""),
      onclick: () => go(METHOD_TABS.includes(state.tab) ? state.tab : "factors") }, t("nav_methods")));
    box.append(grp);
  }
}
function yearsDropdown() {
  const box = document.getElementById("years-dd"), wasOpen = !!box.querySelector(".menu:not([hidden])");
  box.innerHTML = "";
  const btn = el("button", { "aria-haspopup": "true", "aria-expanded": String(wasOpen) }, `${t("years_btn")} ${yearsLabel()}`);
  const menu = el("div", { class: "menu", ...(wasOpen ? {} : { hidden: "" }) });
  const apply = () => { frame(); render(); };
  menu.append(el("div", { class: "years" }, META.years.map(y => el("label", {},
    el("input", { type: "checkbox", ...(state.years.has(y) ? { checked: "" } : {}), onchange: e => {
      if (e.target.checked) state.years.add(y); else if (state.years.size > 1) state.years.delete(y); else e.target.checked = true;
      apply(); } }), String(y)))),
    el("div", { class: "quick" },
      el("button", { class: "link", onclick: () => { state.years = new Set(META.years); apply(); } }, t("years_all")),
      el("button", { class: "link", onclick: () => { state.years = new Set([META.years[META.years.length - 1]]); apply(); } }, t("years_latest"))));
  btn.addEventListener("click", () => { const open = menu.hidden; menu.hidden = !open; btn.setAttribute("aria-expanded", String(open)); });
  box.append(btn, menu);
}
document.addEventListener("click", e => { const dd = document.getElementById("years-dd");
  if (dd && !dd.contains(e.target)) { const m = dd.querySelector(".menu"); if (m) m.hidden = true; } });
function frame() {
  document.title = `${t("brand")} · ${t("title")}`;
  document.getElementById("title").textContent = t("title");
  for (const b of document.querySelectorAll("[data-brand]"))
    b.innerHTML = `${LOGO(true)}<span>CO<span style="font-size:.65em">₂</span>-<span class="tr">tracer</span></span>`;
  for (const lang of document.querySelectorAll(".lang")) { lang.innerHTML = "";
    for (const l of ["de", "fr", "en"]) lang.append(el("button", { class: l === state.lang ? "on" : "", onclick: () => setLang(l) }, l.toUpperCase())); }
  yearsDropdown();
  const sb = document.getElementById("season"); sb.innerHTML = "";
  sb.setAttribute("aria-label", t("season"));
  for (const s of ["all", "winter", "summer"]) sb.append(el("button", { class: s === state.season ? "on" : "",
    onclick: () => { state.season = s; frame(); render(); } }, t("season_" + s)));
  sb.style.display = state.tab === "scenario" ? "none" : "";
  navInto(document.getElementById("nav-side"), false);
  navInto(document.getElementById("nav-top"), true);
  const dt = v => v ? new Date(v).toLocaleString(LOCALE[state.lang], { dateStyle: "medium", timeStyle: "short" }) : "–";
  const foot = document.getElementById("footer"); foot.innerHTML = "";
  foot.append(`${t("data_status", { until: dt(META.data_until), checked: dt(META.last_check || META.generated) })} · `,
              el("button", { class: "link", onclick: () => go("factors") }, t("nav_methods")), " · ENTSO-E, Swissgrid, Electricity Maps");
}
function pageHead() {
  const nodes = [];
  if (METHOD_TABS.includes(state.tab)) {
    nodes.push(el("h2", { class: "page" }, t("nav_methods")),
               el("div", { class: "subtabs mob-only" }, METHOD_TABS.map(k => el("button", { class: k === state.tab ? "on" : "", onclick: () => go(k) }, t(TAB_KEY(k))))));
  } else if (HEAD[state.tab]) {
    const season = state.tab === "scenario" ? "winter" : state.season;
    nodes.push(el("h2", { class: "page" }, t(HEAD[state.tab], { years: yearsLabel(), season: t("season_" + season) })));
  }
  return nodes;
}
async function render() {
  const main = document.getElementById("main");
  main.innerHTML = ""; main.append(el("p", { class: "muted" }, t("loading")));
  try {
    const node = await RENDER[state.tab]();
    main.innerHTML = ""; main.append(...pageHead(), node);
  } catch (e) {
    console.error(e); main.innerHTML = ""; main.append(el("p", {}, String(e)));
  }
}
function linkTo(tab, labelKey) {
  return el("p", {}, el("button", { class: "link", onclick: () => go(tab) }, "ⓘ " + t(labelKey)));
}

// ------------------------------------------------------------------ shared: top strip with both factor sets
function topStrip(a, label) {
  return el("div", {}, el("div", { class: "kpis" },
    kpi(t("top_lc"), `${num(a.int_cons__lifecycle)} ${GU()}`, t("top_prod", { v: num(a.int_prod__lifecycle) })),
    kpi(t("top_direct"), `${num(a.int_cons__direct)} ${GU()}`, t("top_prod", { v: num(a.int_prod__direct) }))));
}
function periodLabel(season = state.season) {
  const ys = [...state.years].sort();
  return `${ys[0]}–${ys[ys.length - 1]} · ${t("season_" + season)}`;
}
function linesBoth(x, rs, col, name, color) {
  return SETS.map(s => ({ x, y: rs.map(r => r[col.replace("{s}", s)]), name: `${name} · ${short(s)}`, type: "scatter",
    mode: "lines", line: { color, width: 2, dash: LINE[s] }, hovertemplate: "%{y:.0f} " + GU() }));
}

// ------------------------------------------------------------------ introduction
const EX_NODES = { FR: { lat: 46.6, lon: 2.5, gen: 50, g: 40 }, DE: { lat: 51.0, lon: 10.4, gen: 60, g: 400 },
                   CH: { lat: 46.8, lon: 8.2, gen: 6, g: 30 }, IT: { lat: 42.9, lon: 12.6, gen: 30, g: 330 } };
const EX_FLOWS = [["FR", "CH", 3], ["DE", "CH", 2], ["CH", "IT", 4], ["FR", "IT", 2]];
const EX_VIA = { "FR-IT": [[44.6, 6.6]] };
const EX_NODE_POS = { FR: "middle left", DE: "top center", CH: "middle right", IT: "bottom center" };
const EX_LABEL = { "DE-CH": [48.9, 9.6, "middle right"], "FR-CH": [46.9, 5.3, "top center"],
                   "CH-IT": [44.9, 10.6, "middle right"], "FR-IT": [44.4, 6.4, "bottom center"] };
function example() {
  const ch_in = { CH: 6, FR: 3, DE: 2 }, chT = 11, chG = (6 * 30 + 3 * 40 + 2 * 400) / chT, exp = 4;
  const share = Object.fromEntries(Object.entries(ch_in).map(([k, v]) => [k, v / chT]));
  const it_in = { IT: 30, FR: 2 + exp * share.FR, CH: exp * share.CH, DE: exp * share.DE };
  const itT = 36, itG = (30 * 330 + exp * chG + 2 * 40) / itT;
  return { ch_in, chT, chG, chD: chT - exp, exp, share, it_in, itT, itG };
}
function icolor(g) {
  const x = Math.min(Math.max(g / 400, 0), 1);
  const stops = [[0, [227, 242, 239]], [0.5, [63, 155, 184]], [1, [0, 51, 93]]];
  const i = x <= 0.5 ? 0 : 1, a = stops[i], b = stops[i + 1], f = (x - a[0]) / (b[0] - a[0]);
  const c = a[1].map((v, k) => Math.round(v + f * (b[1][k] - v)));
  return `rgb(${c.join(",")})`;
}
function nodeSize(z, step, ex) {
  let gen = EX_NODES[z].gen;
  if (z === "CH" && step >= 3) gen = ex.chT;
  if (z === "IT" && step >= 5) gen = ex.itT;
  return 14 + 7 * Math.sqrt(gen);
}
function introMap(step) {
  const ex = example(), data = [];
  if (step >= 2) for (const [a, b, gw] of EX_FLOWS) {
    let g = null, col = "#9a9a9a";
    if (!(a === "CH" && b === "IT" && step < 4)) { g = a === "CH" ? ex.chG : EX_NODES[a].g; col = icolor(g); }
    const pts = [[EX_NODES[a].lat, EX_NODES[a].lon], ...(EX_VIA[a + "-" + b] || []), [EX_NODES[b].lat, EX_NODES[b].lon]];
    const [la1, lo1] = pts[pts.length - 2], [la2, lo2] = pts[pts.length - 1];
    const dist = Math.hypot((lo2 - lo1) * 24, (la2 - la1) * 24 * 1.45);
    const f = Math.max(0.3, 1 - (nodeSize(b, step, ex) / 2 + 6) / dist);
    pts[pts.length - 1] = [la1 + f * (la2 - la1), lo1 + f * (lo2 - lo1)];
    data.push({ type: "scattergeo", lat: pts.map(p => p[0]), lon: pts.map(p => p[1]), mode: "lines+markers", showlegend: false,
      hoverinfo: "skip", line: { width: 1.5 + 1.6 * gw, color: col },
      marker: { symbol: "arrow", angleref: "previous", size: pts.map((_, i) => i === pts.length - 1 ? 18 : 0), color: col } });
    const [ll, lo, pos] = EX_LABEL[a + "-" + b];
    const label = `${gw} GW` + (g !== null && step >= 4 ? ` · ${num(g)} g` : "");
    data.push({ type: "scattergeo", lat: [ll], lon: [lo], mode: "text", text: [`<b>${label}</b>`], showlegend: false,
      hoverinfo: "skip", textfont: { size: 13, color: NAVY }, textposition: pos });
  }
  const zs = Object.keys(EX_NODES), cols = [], texts = [];
  for (const z of zs) {
    let g = EX_NODES[z].g, gen = EX_NODES[z].gen, extra = "";
    if (z === "CH" && step >= 3) { g = ex.chG; gen = ex.chT; extra = " (Pool)"; }
    if (z === "IT" && step >= 5) { g = ex.itG; gen = ex.itT; extra = " (Pool)"; }
    cols.push(g); texts.push(`<b>${country(z)}</b><br>${num(gen)} GW${extra} · ${num(g)} g`);
  }
  data.push({ type: "scattergeo", lat: zs.map(z => EX_NODES[z].lat), lon: zs.map(z => EX_NODES[z].lon), mode: "markers+text",
    text: texts, textposition: zs.map(z => EX_NODE_POS[z]), hoverinfo: "skip", showlegend: false,
    textfont: { size: 12, color: NAVY },
    marker: { size: zs.map(z => nodeSize(z, step, ex)), color: cols, cmin: 0, cmax: 400, colorscale: SEQ, opacity: 0.9,
              line: { width: 2, color: "white" }, colorbar: { title: { text: t("intensity_legend") }, thickness: 12, len: 0.6 } } });
  return chart(data, { height: 520, margin: { l: 0, r: 0, t: 0, b: 0 }, hovermode: false,
    geo: { scope: "europe", projection: { type: "mercator" }, lataxis: { range: [40.5, 53.5] }, lonaxis: { range: [-2.5, 17.5] },
           showcountries: true, countrycolor: "#bdbdbd", showcoastlines: true, coastlinecolor: "#bdbdbd", showland: true,
           landcolor: "#F7FAF9", showocean: true, oceancolor: "#EAF4F7", showframe: false, resolution: 50 } },
    520, { topojsonURL: "static/topojson/", scrollZoom: false });
}
function poolBars(step) {
  const ex = example(); let rs = [];
  if (step === 3) rs = [[`${country("CH")} · Pool`, ex.ch_in]];
  else if (step === 4) rs = [[t("consumed_in", { c: country("CH") }), Object.fromEntries(Object.entries(ex.share).map(([k, v]) => [k, v * ex.chD]))],
                             [t("exported_to", { c: country("IT") }), Object.fromEntries(Object.entries(ex.share).map(([k, v]) => [k, v * ex.exp]))]];
  else if (step >= 5) rs = [[`${country("IT")} · Pool`, ex.it_in]];
  if (!rs.length) return null;
  const ORI = { CH: PALETTE[0], DE: PALETTE[1], FR: PALETTE[2], AT: PALETTE[3], IT: PALETTE[4] };
  const data = ["CH", "FR", "DE", "IT"].map(o => ({ type: "bar", orientation: "h", y: rs.map(r => r[0]),
    x: rs.map(r => r[1][o] || 0), name: country(o), marker: { color: ORI[o], line: { color: "white", width: 2 } },
    text: rs.map(r => (r[1][o] || 0) > 0.4 ? num(r[1][o], 1) : ""), textposition: "inside",
    hovertemplate: `${country(o)}: %{x:.2f} GW<extra></extra>` })).filter(tr => tr.x.some(v => v > 0));
  return chart(data, { barmode: "stack", bargap: 0.35, hovermode: "y unified", margin: { l: 150, r: 10, t: 40, b: 30 },
                       legend: { orientation: "h", y: 1.02, yanchor: "bottom", x: 0 }, yaxis: { autorange: "reversed" } },
               150 + 70 * rs.length);
}
function meritChart() {
  const names = t("merit_techs").split("|"), caps = [25, 10, 15, 12, 20, 4], cost = [3, 12, 45, 70, 95, 160], demand = 68;
  let left = 0, marg = 0, cum = 0; for (let i = 0; i < caps.length; i++) { cum += caps[i]; if (cum < demand) marg = i + 1; }
  const data = names.map((nm, i) => { const x0 = left; left += caps[i];
    return { type: "bar", x: [x0 + caps[i] / 2], y: [cost[i]], width: [caps[i]], name: nm, showlegend: false,
      marker: { color: PALETTE[i], line: { color: "white", width: 2 } }, opacity: i <= marg ? 1 : 0.35,
      text: [nm.replace(", ", ",<br>")], textposition: "outside", cliponaxis: false, textfont: { size: 11 },
      hovertemplate: `${nm}: ${caps[i]} GW · ${cost[i]} €/MWh<extra></extra>` }; });
  return chart(data, { bargap: 0, hovermode: "closest", margin: { l: 60, r: 10, t: 50, b: 50 },
    xaxis: { title: { text: t("merit_x") }, range: [0, 86], showgrid: false }, yaxis: { title: { text: t("merit_y") }, range: [0, 200], gridcolor: "#ececec" },
    shapes: [{ type: "line", x0: demand, x1: demand, y0: 0, y1: 1, yref: "paper", line: { color: NAVY, width: 2, dash: "dash" } },
             { type: "line", x0: 0, x1: 1, xref: "paper", y0: cost[marg], y1: cost[marg], line: { color: "#5a5a5a", width: 1.5, dash: "dot" } }],
    annotations: [{ x: demand, y: 1.04, yref: "paper", text: t("merit_demand"), showarrow: false },
                  { x: 0.01, xref: "paper", xanchor: "left", y: cost[marg] + 8, text: t("merit_price"), showarrow: false }] }, 420);
}
async function renderIntro() {
  const root = el("div", {}, md(t("intro_text")), h2(t("intro_pool_h")));
  const titles = t("step_titles").split("|");
  const box = el("div");
  const draw = () => {
    box.innerHTML = "";
    const steps = el("div", { class: "steps" }, titles.map((ti, i) => el("button", { class: state.step === i + 1 ? "on" : "",
      onclick: () => { state.step = i + 1; draw(); } }, `${i + 1} · ${ti}`)));
    const right = el("div", {}, h3(`${t("intro_step")} ${state.step} · ${titles[state.step - 1]}`), md(t("step_text_" + state.step)),
                     el("div", { class: "calc" }, el("div", { class: "h" }, t("calc_h")), md(t("step_calc_" + state.step))));
    const pb = poolBars(state.step);
    if (pb) right.append(cap(t("pool_bar_title")), pb);
    right.append(el("div", { class: "nav2" },
      el("button", { class: "btn", onclick: () => { state.step = Math.max(1, state.step - 1); draw(); }, ...(state.step === 1 ? { disabled: "" } : {}) }, "← " + t("intro_prev")),
      el("button", { class: "btn primary", onclick: () => { state.step = Math.min(6, state.step + 1); draw(); }, ...(state.step === 6 ? { disabled: "" } : {}) }, t("intro_next") + " →")));
    if (state.step === 6) right.append(linkTo("method", "more_in_sources"));
    box.append(steps, el("div", { class: "grid-intro" }, introMap(state.step), right), cap(t("intro_example_note")));
  };
  draw();
  root.append(box, h2(t("intro_merit_h")),
              el("div", { class: "grid-merit" }, md(t("intro_merit_text")), el("div", {}, meritChart(), cap(t("merit_caption")))));
  return root;
}

// ------------------------------------------------------------------ overview
async function monthly() { return rows(await getJSON("monthly.json")); }
async function renderOverview() {
  const m = selected(await monthly()), a = ratios(sum(m));
  const root = el("div");
  root.append(el("div", { class: "kpis" },
    ...SETS.map(s => kpi(t("kpi_cons", { set: setLabel(s) }), `${num(a["int_cons__" + s])} ${GU()}`, t("kpi_prod", { v: num(a["int_prod__" + s]) }))),
    kpi(t("kpi_imp"), pct(a.imp_consumed / a.D), t("kpi_of", { a: num(a.imp_consumed / 4e6, 1), b: num(a.D / 4e6, 1) })),
    kpi(t("kpi_reexp"), pct(a.imp_reexported / a.I), t("kpi_of_imported", { a: num(a.imp_reexported / 4e6, 1), b: num(a.I / 4e6, 1) }))));
  const ms = byMonth(m), x = ms.map(monthDate);
  const data = ["cons", "prod", "marg", "stat"].flatMap(k => linesBoth(x, ms, `int_${k}__{s}`, t("m_" + k), MEASURE_COLOR[k]));
  root.append(h2(t("monthly_int")), chart(data, { yaxis: { title: { text: GU() }, gridcolor: "#ececec" } }),
              cap(t("both_sets_note") + " " + t("overview_caption")));
  const groups = {};
  for (const r of m) { const k = state.season === "winter" ? winterLabel(winterKey(r.year, r.month)) : String(r.year);
                       (groups[k] = groups[k] || []).push(r); }
  const keys = Object.keys(groups).sort();
  const sums = keys.map(k => ratios(sum(groups[k])));
  const maxD = Math.max(...sums.map(s => s.D));
  const head = [state.season === "winter" ? t("col_winter") : t("col_year"), t("col_cons_twh"), t("col_prod_twh"), t("col_imp_twh"),
                t("col_impcons_twh"), t("col_impreexp_twh"), t("col_exp_twh"),
                ...SETS.map(s => t("col_cons_int", { s: short(s) })), ...SETS.map(s => t("col_prod_int", { s: short(s) })),
                ...SETS.map(s => t("col_em_kt", { s: short(s) }))];
  const body = keys.map((k, i) => [k, sums[i]]).filter(([, s]) => s.D > 0.01 * maxD).map(([k, s]) =>
    [k, num(s.D / 4e6, 1), num(s.prod / 4e6, 1), num(s.I / 4e6, 1), num(s.imp_consumed / 4e6, 1), num(s.imp_reexported / 4e6, 1),
     num(s.E / 4e6, 1), ...SETS.map(z => num(s["int_cons__" + z])), ...SETS.map(z => num(s["int_prod__" + z])),
     ...SETS.map(z => num(s["em_cons__" + z] / 4e6))]);
  root.append(table(head, body, { scroll: true }));
  return root;
}

// ------------------------------------------------------------------ 15-minute explorer
async function renderExplorer() {
  const m = selected(await monthly()), a = ratios(sum(m));
  const root = el("div", {}, topStrip(a, periodLabel()));
  const months = META.qh_months.filter(k => state.years.has(+k.slice(0, 4)) && SEASON_MONTHS[state.season].includes(+k.slice(5, 7)));
  if (!months.length) { root.append(el("p", {}, t("no_data_period"))); return root; }
  const last = months[months.length - 1];
  if (!state.ex.start || !months.includes(state.ex.start.slice(0, 7))) state.ex.start = last + "-01";
  const ctr = el("div", { class: "inline-controls" });
  const start = el("input", { type: "date", value: state.ex.start, min: months[0] + "-01" });
  start.addEventListener("change", () => { state.ex.start = start.value; render(); });
  const span = el("select", {}, [7, 14, 31].map(n => el("option", { value: n, ...(n === state.ex.span ? { selected: "" } : {}) }, `${n} d`)));
  span.addEventListener("change", () => { state.ex.span = +span.value; render(); });
  const by = el("select", {}, ["origin", "tech"].map(k => el("option", { value: k, ...(k === state.ex.by ? { selected: "" } : {}) }, t(k === "origin" ? "by_origin" : "by_tech"))));
  by.addEventListener("change", () => { state.ex.by = by.value; render(); });
  ctr.append(el("div", {}, el("label", {}, t("period")), start), el("div", {}, el("label", {}, "↔"), span),
             el("div", {}, el("label", {}, t("split_by")), by));
  root.append(ctr);
  const a0 = new Date(state.ex.start + "T00:00:00"), b0 = new Date(a0.getTime() + state.ex.span * 864e5);
  const need = [];
  for (let d = new Date(a0.getFullYear(), a0.getMonth(), 1); d < b0; d.setMonth(d.getMonth() + 1))
    need.push(`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`);
  const parts = await Promise.all(need.filter(k => META.qh_months.includes(k)).map(k => getJSON(`qh/${k}.json`)));
  const cols = parts.length ? Object.keys(parts[0]).filter(k => Array.isArray(parts[0][k])) : [];
  const w = {}; for (const c of cols) w[c] = [];
  for (const p of parts) for (let i = 0; i < p.utc.length; i++) if (p.utc[i] >= a0.getTime() && p.utc[i] < b0.getTime())
    for (const c of cols) w[c].push(p[c][i]);
  if (!w.utc || !w.utc.length) { root.append(el("p", {}, t("no_data_period"))); return root; }
  const x = w.utc.map(v => new Date(v));
  const keys = state.ex.by === "origin" ? META.origin_groups : META.tech_groups;
  const stack = keys.map((k, i) => { const c = (state.ex.by === "origin" ? "cons_origin__" : "cons_tech__") + k;
    return w[c] && w[c].some(v => v) ? { x, y: w[c], name: state.ex.by === "origin" ? country(k) : tc("GROUP", k), type: "scatter",
      mode: "lines", stackgroup: "c", line: { width: 0.5, color: "white" }, fillcolor: PALETTE[i % 8], hovertemplate: "%{y:,.0f} MW" } : null; }).filter(Boolean);
  root.append(chart(stack, { yaxis: { title: { text: t("mw_consumed") }, gridcolor: "#ececec" } }, 360));
  const ints = ["cons", "prod", "marg", "stat"].flatMap(k => SETS.map(s => ({ x, y: w[`int_${k}__${s}`], name: `${t("m_" + k)} · ${short(s)}`,
    type: "scatter", mode: "lines", line: { color: MEASURE_COLOR[k], width: 2, dash: LINE[s] }, hovertemplate: "%{y:.0f} " + GU() })));
  root.append(chart(ints, { yaxis: { title: { text: GU() }, gridcolor: "#ececec" } }, 340), cap(t("both_sets_note")));
  root.append(chart([{ x, y: w.I, name: t("imports"), type: "scatter", mode: "lines", line: { color: PALETTE[1], width: 2 } },
                     { x, y: w.E.map(v => -v), name: t("exports_neg"), type: "scatter", mode: "lines", line: { color: PALETTE[0], width: 2 } },
                     { x, y: w.imp_reexported, name: t("reexp_pooled"), type: "scatter", mode: "lines", line: { color: PALETTE[6], width: 2, dash: "dot" } }],
                    { yaxis: { title: { text: "MW" }, gridcolor: "#ececec" } }, 280));
  return root;
}

// ------------------------------------------------------------------ imports
async function renderImports() {
  const m = selected(await monthly()), a = ratios(sum(m)), ms = byMonth(m), x = ms.map(monthDate);
  const root = el("div", {}, topStrip(a, periodLabel()), md(t("imports_intro")));
  const ORI = { CH: PALETTE[0], DE: PALETTE[1], FR: PALETTE[2], AT: PALETTE[3], IT: PALETTE[4] };
  const bars = META.neighbours.filter(nb => ms.length && ("imp_cons__" + nb) in ms[0]).map(nb => ({ type: "bar", x,
    y: ms.map(r => r["imp_cons__" + nb] / 4e6), name: `${country(nb)} · ${t("consumed")}`, marker: { color: ORI[nb] }, hovertemplate: "%{y:.2f} TWh" }));
  bars.push({ type: "bar", x, y: ms.map(r => r.imp_reexported / 4e6), name: t("all_borders_reexp"), marker: { color: "#c9c9c9" }, hovertemplate: "%{y:.2f} TWh" });
  root.append(chart(bars, { barmode: "stack", bargap: 0.15, yaxis: { title: { text: t("twh_month") }, gridcolor: "#ececec" } }));
  root.append(chart([
    { x, y: ms.map(r => r.imp_consumed / r.D), name: t("share_cons_imports"), type: "scatter", mode: "lines", line: { color: PALETTE[1], width: 2 }, hovertemplate: "%{y:.0%}" },
    { x, y: ms.map(r => r.imp_reexported / r.I), name: t("share_imp_reexp"), type: "scatter", mode: "lines", line: { color: PALETTE[6], width: 2 }, hovertemplate: "%{y:.0%}" },
    { x, y: ms.map(r => r.transit_swissgrid / r.I), name: t("ref_swissgrid"), type: "scatter", mode: "lines", line: { color: "#8c8c8c", width: 2, dash: "dot" }, hovertemplate: "%{y:.0%}" }],
    { yaxis: { title: { text: t("share") }, tickformat: ".0%", rangemode: "tozero", gridcolor: "#ececec" } }), cap(t("imports_caption")));
  const body = META.neighbours.filter(nb => ("imp_cons__" + nb) in a).map(nb => [country(nb),
    num((a["imp_cons__" + nb] + a["imp_reexp__" + nb]) / 4e6, 2), num(a["imp_cons__" + nb] / 4e6, 2), num(a["imp_reexp__" + nb] / 4e6, 2), num(a["exp__" + nb] / 4e6, 2)]);
  root.append(table([t("col_border"), t("col_imp_twh"), t("col_cons_ch_twh"), t("col_reexp_twh"), t("col_exp_twh")], body));
  return root;
}

// ------------------------------------------------------------------ origin of emissions
async function renderOrigin() {
  const m = selected(await monthly()), a = ratios(sum(m));
  const o = selected(rows(await getJSON("origin.json")));
  const root = el("div", {}, topStrip(a, periodLabel()), md(t("origin_intro")));
  const byO = {}; for (const r of o) byO[r.origin] = (byO[r.origin] || 0) + r.kt__lifecycle;
  const top = Object.keys(byO).sort((p, q) => byO[q] - byO[p]).slice(0, 9);
  const g = r => top.includes(r.origin) ? r.origin : "ZZ";
  const order = [...top, ...(o.some(r => !top.includes(r.origin)) ? ["ZZ"] : [])];
  const label = k => k === "ZZ" ? t("other") : country(k);
  const named = Object.fromEntries(["CH", "DE", "FR", "AT", "IT"].map((k, i) => [k, PALETTE[i]]));
  const grey = ["#5a5a5a", "#7a7a7a", "#9a9a9a", "#b5b5b5", "#cdcdcd"]; let gi = 0;
  const colors = Object.fromEntries(order.map(k => [k, named[k] || grey[Math.min(gi++, 4)]]));
  const years = [...new Set(o.map(r => r.year))].sort();
  let ymax = 0; for (const s of SETS) for (const y of years) ymax = Math.max(ymax, o.filter(r => r.year === y).reduce((p, r) => p + r["kt__" + s], 0));
  const grid = el("div", { class: "grid2" });
  for (const s of SETS) {
    const data = order.map(k => ({ type: "bar", x: years.map(String), y: years.map(y => o.filter(r => r.year === y && g(r) === k).reduce((p, r) => p + r["kt__" + s], 0)),
      name: label(k), marker: { color: colors[k] }, showlegend: s === "lifecycle", hovertemplate: `${label(k)}: %{y:,.0f} ${KT()}` }));
    grid.append(chart(data, { barmode: "stack", bargap: 0.25, title: { text: setLabel(s), x: 0, font: { size: 14 } },
                              yaxis: { title: { text: t("kt_year", { s: short(s) }) }, range: [0, ymax * 1.05], gridcolor: "#ececec" } }, 420));
  }
  root.append(grid, cap(t("origin_caption")));
  const groups = META.tech_groups, g2 = el("div", { class: "grid2" });
  for (const s of SETS) {
    const body = order.map(k => [label(k), ...groups.map(gr => num(o.filter(r => g(r) === k && r.group === gr).reduce((p, r) => p + r["kt__" + s], 0)))]);
    g2.append(el("div", {}, el("p", {}, el("strong", {}, `${t("origin_by_tech")} · ${setLabel(s)}`)),
                 table([t("col_origin"), ...groups.map(gr => tc("GROUP", gr))], body, { scroll: true })));
  }
  root.append(g2, el("p", {}, el("strong", {}, t("origin_energy"))));
  const body = order.map(k => { const rs = o.filter(r => g(r) === k), en = rs.reduce((p, r) => p + r.mwh, 0) / 1e6;
    const kt = Object.fromEntries(SETS.map(s => [s, rs.reduce((p, r) => p + r["kt__" + s], 0)]));
    return [label(k), num(en, 1), ...SETS.map(s => num(kt[s], 1)), ...SETS.map(s => num(kt[s] / en, 1))]; });
  root.append(table([t("col_origin"), t("col_cons_ch_twh"), ...SETS.map(s => `${KT()} · ${short(s)}`), ...SETS.map(s => `${GU()} · ${short(s)}`)], body));
  return root;
}

// ------------------------------------------------------------------ daily and seasonal patterns
async function renderPatterns() {
  const m = selected(await monthly()), a = ratios(sum(m));
  const root = el("div", {}, topStrip(a, periodLabel()));
  const h = selected(rows(await getJSON("heat.json")));
  const mos = [...new Set(h.map(r => r.month))].sort((p, q) => p - q), names = monthsShort();
  const z = {}; let zmax = 0;
  for (const s of SETS) {
    z[s] = mos.map(mo => [...Array(24).keys()].map(hr => { const rs = h.filter(r => r.month === mo && r.hour === hr);
      const D = rs.reduce((p, r) => p + r.D, 0); return D > 0 ? rs.reduce((p, r) => p + r["em_cons__" + s], 0) / D : null; }));
    zmax = Math.max(zmax, ...z[s].flat().filter(v => v !== null));
  }
  const grid = el("div", { class: "grid2" });
  for (const s of SETS) grid.append(chart([{ type: "heatmap", z: z[s], x: [...Array(24).keys()], y: mos.map(mo => names[mo - 1]),
    xgap: 2, ygap: 2, zmin: 0, zmax, colorscale: SEQ, colorbar: { title: { text: GU() } }, hovertemplate: "%{y} %{x}:00 · %{z:.0f} " + GU() + "<extra></extra>" }],
    { title: { text: setLabel(s), x: 0, font: { size: 14 } }, hovermode: "closest", xaxis: { title: { text: t("hour_local") }, dtick: 3 },
      yaxis: { autorange: "reversed" } }, 420));
  root.append(grid);
  const hist = (await getJSON("hist.json")); const hs = selected(hist.rows);
  const data = SETS.map(s => { const c = {}; for (const r of hs) for (const [b, n] of r[s]) c[b] = (c[b] || 0) + n;
    const bins = Object.keys(c).map(Number).sort((p, q) => q - p), tot = bins.reduce((p, b) => p + c[b], 0);
    let cum = 0; const x = [], y = []; for (const b of bins) { x.push(100 * cum / tot); y.push((b + 0.5) * hist.bin); cum += c[b]; x.push(100 * cum / tot); y.push((b + 0.5) * hist.bin); }
    return { x, y, name: setLabel(s), type: "scatter", mode: "lines", line: { color: PALETTE[0], width: 2, dash: LINE[s] },
             hovertemplate: "%{x:.0f} % · %{y:.0f} " + GU() + "<extra></extra>" }; });
  root.append(chart(data, { xaxis: { title: { text: t("pct_intervals") } }, yaxis: { title: { text: t("sorted_int") }, gridcolor: "#ececec" }, hovermode: "closest" }, 300));
  return root;
}

// ------------------------------------------------------------------ marginal view
async function renderMarginal() {
  const m = selected(await monthly()), a = ratios(sum(m)), ms = byMonth(m), x = ms.map(monthDate);
  const root = el("div", {}, topStrip(a, periodLabel()), md(t("marg_short")), linkTo("intro", "intro_merit_h"));
  root.append(chart(["cons", "marg", "stat"].flatMap(k => linesBoth(x, ms, `int_${k}__{s}`, t("m_" + k), MEASURE_COLOR[k])),
                    { yaxis: { title: { text: GU() }, gridcolor: "#ececec" } }), cap(t("both_sets_note") + " " + t("marg_caption")));
  const mef = rows(await getJSON("mef.json")).filter(r => state.years.has(r.year) && (state.season === "all" || r.season === state.season));
  if (mef.length) {
    const seas = ["winter", "summer"].filter(s => mef.some(r => r.season === s));
    const cols = SETS.flatMap(s => seas.flatMap(se => ["low", "mid", "high"].map(lv => [s, se, lv])));
    const keys = [...new Set(mef.map(r => `${r.neighbour}|${r.year}`))].sort();
    const body = keys.map(k => { const [nb, y] = k.split("|"); return [`${country(nb)} · ${y}`, ...cols.map(([s, se, lv]) => {
      const r = mef.find(q => q.neighbour === nb && String(q.year) === y && q.set === s && q.season === se && q.level === lv);
      return r ? num(r.mef) : "–"; })]; });
    root.append(el("p", {}, el("strong", {}, t("mef_table"))),
                table([`${t("neighbour")} · ${t("col_year")}`, ...cols.map(([s, se, lv]) => `${short(s)} · ${t(se)} · ${t(lv)}`)], body, { scroll: true }),
                cap(t("mef_table_caption")));
  }
  const mr = selected(rows(await getJSON("merit.json")));
  const cats = [...new Set(mr.map(r => r.cat))];
  const nbs = META.neighbours.filter(nb => mr.some(r => r.nb === nb));
  const tot = Object.fromEntries(nbs.map(nb => [nb, mr.filter(r => r.nb === nb).reduce((p, r) => p + r.mw, 0)]));
  const body = cats.map(c => [c === "fallback" ? t("avg_mix_fallback") : tc("CAT", c), ...nbs.map(nb =>
    pct(mr.filter(r => r.nb === nb && r.cat === c).reduce((p, r) => p + r.mw, 0) / tot[nb]))]);
  root.append(el("p", {}, el("strong", {}, t("merit_share"))), table(["", ...nbs.map(country)], body));
  return root;
}

// ------------------------------------------------------------------ winter power scenario
function wintersText(rs) {
  const ks = {}; for (const r of rs) { const k = winterKey(r.year, r.month); (ks[k] = ks[k] || new Set()).add(r.month); }
  const names = monthsShort();
  return Object.keys(ks).map(Number).sort().map(k => { const ms = [...ks[k]].sort((p, q) => (p < 10) - (q < 10) || p - q);
    return winterLabel(k) + (ms.length < 6 ? ` (${t("sc_eu_partial", { m: names[ms[0] - 1] + "–" + names[ms[ms.length - 1] - 1] })})` : ""); }).join(", ");
}
async function renderScenario() {
  const mAll = await monthly(), mw = selected(mAll, "winter");
  const root = el("div", {}, cap(t("winter_only_note")), topStrip(ratios(sum(mw)), periodLabel("winter")), md(t("sc_short")));
  const g = META.grid, sc = state.sc, RS = META.reserve || null;
  sc.res ||= "off"; sc.rtwh ||= 0.5; sc.fuel ||= "gas";
  const ctrl = el("div");
  const twhs = RS ? [0, ...g.twh] : g.twh;
  ctrl.append(el("div", { class: "inline-controls" }, el("div", {}, el("label", {}, t("sc_twh")),
    (() => { const s = el("select", {}, twhs.map(v => el("option", { value: v, ...(v === sc.twh ? { selected: "" } : {}) }, v === 0 ? t("sc_twh0") : num(v, 1))));
             s.addEventListener("change", () => { sc.twh = +s.value; render(); }); return s; })())));
  const mwFlat = num(sc.twh * 1e6 / (182 * 24));
  const radios = (key, opts, fmt) => opts.map(o => el("label", { class: "opt" },
    el("input", { type: "radio", name: key, value: o, ...(sc[key] === o ? { checked: "" } : {}), onchange: () => { sc[key] = o; render(); } }), " ", fmt(o)));
  const toggle = (labelKey, whatKey, opts, fmt, key, extraLeft = [], whatVars = {}) => {
    const extra = sc[key] === "flat" ? { twh: num(sc.twh, 1), mw: mwFlat } : {};
    const optText = t("sc_opt_" + sc[key], extra);
    return el("div", { class: "toggle" }, el("div", {}, el("div", { class: "lbl" }, t(labelKey)), radios(key, opts, fmt), ...extraLeft),
              el("div", {}, md(t(whatKey, whatVars)), optText !== "sc_opt_" + sc[key] ? cap(optText) : null));
  };
  ctrl.append(toggle("sc_disp", "sc_disp_what", g.disp, o => t("sc_" + o), "disp"),
              toggle("sc_replace", "sc_rep_what", g.rep, o => t(o === "imports" ? "sc_rep_imports" : "sc_rep_domestic"), "rep"),
              toggle("sc_redispatch", "sc_red_what", g.red, o => t("sc_red_" + o), "red"));
  if (RS) {
    const amount = sc.res === "fixed" ? [el("div", { class: "inline-controls" }, el("div", {}, el("label", {}, t("sc_res_amount")),
      (() => { const s = el("select", {}, RS.fixed.map(v => el("option", { value: v, ...(v === sc.rtwh ? { selected: "" } : {}) }, num(v, 2) + " TWh")));
               s.addEventListener("change", () => { sc.rtwh = +s.value; render(); }); return s; })()))] : [];
    const never = sc.res === "clearing" && !RS.clearing_hits ? [el("p", { class: "note" }, t("sc_res_never"))] : [];
    ctrl.append(toggle("sc_res", "sc_res_what", ["off", "clearing", "fixed"], o => t("sc_res_" + o), "res", [...amount, ...never]));
    if (sc.res !== "off") ctrl.append(toggle("sc_fuel", "sc_fuel_what", ["gas", "hvo"], o => t("sc_fuel_" + o), "fuel", [],
      { gd: num(RS.ef.gas.direct), gl: num(RS.ef.gas.lifecycle), hd: num(RS.ef.hvo.direct), hl: num(RS.ef.hvo.lifecycle) }));
  }
  ctrl.append(cap(t("sc_cap_info", { mw: num(META.wasta_mw) })));
  root.append(ctrl, el("details", {}, el("summary", {}, t("sc_options_h")), md(t("sc_options_text"))));

  // ---- which precomputed variants: hydro alone (H) and hydro + reserve plants (C)
  const resOn = RS && sc.res !== "off";
  if (sc.twh === 0 && !resOn) { root.append(el("p", { class: "note" }, t("sc_none"))); return root; }
  const find = (twh, disp, res, rtwh) => META.scenarios.find(q => q.twh === twh && q.disp === disp && q.rep === sc.rep && q.red === sc.red
    && (q.res || "off") === res && (res !== "fixed" || q.rtwh === rtwh));
  const vH = sc.twh > 0 ? find(sc.twh, sc.disp, "off") : null;
  if (sc.twh > 0 && !vH) { root.append(el("p", { class: "note" }, t("sc_not_computed"))); return root; }
  let vC = null, noEffect = false;
  if (resOn) {
    if (!RS.hydro.includes(sc.twh)) { root.append(el("p", { class: "note" }, t("sc_res_only012"))); return root; }
    if (sc.res === "clearing" && !RS.clearing_hits) noEffect = true;
    else { vC = find(sc.twh, sc.twh === 0 ? "flat" : sc.disp, sc.res, sc.res === "fixed" ? sc.rtwh : 0);
           if (!vC) { root.append(el("p", { class: "note" }, t("sc_not_computed"))); return root; } }
  }
  if (!vH && !vC) { root.append(el("p", { class: "note" }, t("sc_res_never"))); return root; }
  const [SH, SC] = await Promise.all([vH ? getJSON(`scenarios/${vH.key}.json`) : null, vC ? getJSON(`scenarios/${vC.key}.json`) : null]);
  const sel = r => state.years.has(r.year) && isWinter(r.month);
  const monH = SH ? rows(SH.monthly).filter(sel) : null, monC = SC ? rows(SC.monthly).filter(sel) : null;
  const ref = monC || monH, nW = Math.max(ref.length / 6, 1e-9);
  const dEF = s => resOn ? RS.ef[sc.fuel][s] - RS.ef.slot[s] : 0;
  const whatRes = sc.res === "fixed" ? `${num(sc.rtwh, 2)} TWh` : t("sc_res_clearing"), fuel = t("sc_fuel_" + sc.fuel).replace(/ \(.*\)$/, "");
  const sg = (v, d = 1) => (v >= 0 ? "+" : "−") + num(Math.abs(v), d);
  // intensity (g/kWh) and emissions (kt) of Swiss consumption over a set of months: today, hydro alone, both
  const chInt = (rs, pre, s, corr) => rs.reduce((p, r) => p + r[`${pre}em_cons__${s}`] + (corr ? dEF(s) * (r.Rc || 0) : 0), 0) / rs.reduce((p, r) => p + r[pre + "D"], 0);
  const chKt = (rs, pre, s, corr) => rs.reduce((p, r) => p + r[`${pre}em_cons__${s}`] + (corr ? dEF(s) * (r.Rc || 0) : 0), 0) / 4 / 1e6;
  const three = (rsH, rsC, fn, s) => { const today = fn(rsC || rsH, "b_", s, false), hy = rsH ? fn(rsH, "s_", s, false) : today;
    return { today, hy, both: rsC ? fn(rsC, "s_", s, true) : hy }; };
  // emissions in Europe by zone (kt per winter), attributed via consumption or from generation; reserve added per fuel
  const zoneSel = Z => Z ? rows(Z.zones).filter(sel) : [];
  const zH = zoneSel(SH), zC = zoneSel(SC);
  const resByZone = s => { const o = {}; if (!monC) return o;
    o.CH = dEF(s) * monC.reduce((p, r) => p + (r.Rc || 0), 0) / 4 / 1e6;
    for (const nb of META.neighbours) o[nb] = dEF(s) * monC.reduce((p, r) => p + (r["Rx__" + nb] || 0), 0) / 4 / 1e6;
    return o; };
  const zoneDelta = (zr, kind, s) => { const o = {}; for (const r of zr) o[r.zone] = (o[r.zone] || 0) + (r[`s_em_${kind}_${s}_t`] - r[`b_em_${kind}_${s}_t`]) / 1000; return o; };
  const genRes = s => monC ? dEF(s) * monC.reduce((p, r) => p + (r.R || 0), 0) / 4 / 1e6 : 0;

  // ---- key figures: value with hydro alone, then the two comparisons with today
  const kp = (label, big, unit, lines) => el("div", { class: "kpi" }, el("div", { class: "lab" }, label),
    el("div", { class: "val" }, big, el("span", { class: "unit" }, " " + unit)),
    ...lines.filter(Boolean).map(([c, txt]) => el("div", { class: "sub2" }, el("span", { class: "sw " + c }), txt)));
  for (const s of SETS) {
    const I = three(monH, monC, chInt, s), K = three(monH, monC, chKt, s);
    const eH = Object.values(zoneDelta(zH, "gen", s)).reduce((p, q) => p + q, 0) / nW;
    const eC = monC ? (Object.values(zoneDelta(zC, "gen", s)).reduce((p, q) => p + q, 0) + genRes(s)) / nW : eH;
    const lH = sc.twh > 0, lC = resOn;
    root.append(el("div", { class: "kpis" },
      kp(t("sc_k_int", { set: setLabel(s) }), num(I.hy), GU(), [
        lH && ["hydro", `${sg(I.hy - I.today)} ${GU()} ` + t("sc_l_hydro", { d: "", b: num(I.today), twh: num(sc.twh, 1) }).trim()],
        lC && ["res", `${sg(I.both - I.today)} ${GU()} ` + t("sc_l_res", { d: "", b: num(I.today), twh: num(sc.twh, 1), mw: num(RS.mw), what: whatRes, fuel, v: num(I.both) }).trim()]]),
      kp(t("sc_k_em", { set: setLabel(s) }), num(K.hy / nW), KT(), [
        lH && ["hydro", `${sg((K.hy - K.today) / nW, 0)} ${KT()} ` + t("sc_l_hydro", { d: "", b: num(K.today / nW), twh: num(sc.twh, 1) }).trim()],
        lC && ["res", `${sg((K.both - K.today) / nW, 0)} ${KT()} ` + t("sc_l_res", { d: "", b: num(K.today / nW), twh: num(sc.twh, 1), mw: num(RS.mw), what: whatRes, fuel, v: num(K.both / nW) }).trim()]]),
      kp(t("sc_k_eu", { set: setLabel(s) }), sg(lH ? eH : eC, 0), KT(), [
        lH && ["hydro", t("sc_l_eu_hydro", { d: `${sg(eH, 0)} ${KT()}`, twh: num(sc.twh, 1) })],
        lC && ["res", t("sc_l_eu_res", { d: `${sg(eC, 0)} ${KT()}`, twh: num(sc.twh, 1), inc: `${sg(eC - eH, 0)} ${KT()}` })]])));
  }
  if (noEffect) root.append(el("p", { class: "note" }, t("sc_res_never")));

  // ---- double bars: hydro alone from zero, then the reserve plants from the tip of the first bar
  const legendH = t("sc_bar_hydro", { twh: num(sc.twh, 1) }), legendR = t("sc_bar_res", { what: whatRes, fuel });
  const dbl = (names, a, inc, unit, title, dec) => {
    const tr = [];
    const hov = `%{x:,.${dec}f} ${unit}`;
    if (sc.twh > 0) tr.push({ type: "bar", orientation: "h", y: names, x: a, name: legendH, marker: { color: TEAL }, offsetgroup: "h", hovertemplate: hov });
    if (resOn && monC) {
      tr.push({ type: "bar", orientation: "h", y: names, x: inc, base: a, name: legendR, offsetgroup: "r",
                marker: { color: "rgba(224,138,46,0.25)", line: { color: "#E08A2E", width: 1 }, pattern: { shape: "/", fgcolor: "#E08A2E", size: 6, solidity: 0.35 } },
                customdata: a.map((v, i) => v + inc[i]), hovertemplate: `%{x:+,.${dec}f} → %{customdata:,.${dec}f} ${unit}` });
      tr.push({ type: "scatter", mode: "markers", y: names, x: a.map((v, i) => v + inc[i]), name: t("sc_bar_both"),
                marker: { symbol: "line-ns", size: 24, line: { width: 2.5, color: NAVY } }, hovertemplate: hov });
    }
    return chart(tr, { barmode: "group", bargap: 0.3, hovermode: "y unified", title: { text: `${title} · ${unit}`, x: 0, font: { size: 14 } },
      margin: { l: 120, r: 20, t: 40, b: 40 }, yaxis: { autorange: "reversed" },
      xaxis: { gridcolor: "#e4eeec", zeroline: true, zerolinecolor: NAVY, zerolinewidth: 1.5 },
      legend: { orientation: "h", y: -0.08, yanchor: "top" } }, Math.max(300, 110 + names.length * 34));
  };
  // Europe by country (consumption-attributed), per winter
  if (zH.length || zC.length) {
    root.append(h3(t("sc_eu_country_h")), md(t("sc_eu_country_text")));
    const gr = el("div", { class: "grid2" });
    for (const s of SETS) {
      const aH = zoneDelta(zH, "cons", s), aC = zoneDelta(zC, "cons", s), rz = resByZone(s);
      const zones = [...new Set([...Object.keys(aH), ...Object.keys(aC)])];
      const vals = zones.map(z => { const a = (aH[z] || 0) / nW, c = monC ? ((aC[z] || 0) + (rz[z] || 0)) / nW : a; return { z, a, inc: c - a }; });
      const top = vals.sort((p, q) => Math.max(Math.abs(q.a), Math.abs(q.a + q.inc)) - Math.max(Math.abs(p.a), Math.abs(p.a + p.inc))).slice(0, 10);
      const ta = vals.reduce((p, o) => p + o.a, 0), ti = vals.reduce((p, o) => p + o.inc, 0);
      gr.append(dbl([...top.map(o => country(o.z)), t("sc_eu_all")], [...top.map(o => o.a), ta], [...top.map(o => o.inc), ti], KT(), setLabel(s), 0));
    }
    root.append(gr);
  }
  // Swiss intensity per winter
  root.append(h3(t("sc_winter_h")), md(t("sc_winter_text")));
  const byW = rs => { const o = {}; for (const r of rs || []) (o[winterLabel(winterKey(r.year, r.month))] ||= []).push(r); return o; };
  const wH = byW(monH), wC = byW(monC), wk = Object.keys(monC ? wC : wH).sort();
  const gw = el("div", { class: "grid2" });
  for (const s of SETS) {
    const a = [], inc = [];
    for (const k of [...wk, null]) {
      const I = k === null ? three(monH, monC, chInt, s) : three(wH[k], wC[k], chInt, s);
      a.push(I.hy - I.today); inc.push(I.both - I.hy);
    }
    gw.append(dbl([...wk, t("sc_mean")], a, inc, GU(), setLabel(s), 1));
  }
  root.append(gw);

  // ---- energy balance per winter
  const balance = monC || monH;
  root.append(h3(t("sc_balance_winter")));
  const bw = byW(balance);
  root.append(table([t("sc_season"), t("sc_added"), ...(resOn && monC ? [t("sc_res_twh")] : []), t("sc_imp_avoided"), t("sc_exp_added"), t("sc_dom_displaced"), t("sc_gen_abroad")],
    Object.keys(bw).sort().map(kk => { const q = sum(bw[kk]);
      return [kk, num(q.H / 4e6, 2), ...(resOn && monC ? [num((q.R || 0) / 4e6, 2)] : []), num(-q.dI / 4e6, 2), num(q.dE / 4e6, 2), num(q.dom / 4e6, 2), num(q.dG / 4e6, 2)]; })));

  // ---- monthly charts (winter months only; gaps in summer)
  const S = SC || SH;
  const all = rows(S.monthly).filter(r => state.years.has(r.year)).sort((p, q) => p.year - q.year || p.month - q.month);
  if (all.length) {
    const first = all[0], lastR = all[all.length - 1], x = [], rr = [];
    for (let y = first.year, mo = first.month; y < lastR.year || (y === lastR.year && mo <= lastR.month); mo === 12 ? (y++, mo = 1) : mo++) {
      x.push(`${y}-${String(mo).padStart(2, "0")}-01`); rr.push(all.find(r => r.year === y && r.month === mo && isWinter(mo)) || null); }
    const line = (pre, s, name, color) => ({ x, y: rr.map(r => r && r[pre + "D"] > 0 ? (r[`${pre}em_cons__${s}`] + (pre === "s_" && SC ? dEF(s) * (r.Rc || 0) : 0)) / r[pre + "D"] : null),
      name: `${name} · ${short(s)}`, type: "scatter", mode: "lines", line: { color, width: 2, dash: LINE[s] }, hovertemplate: "%{y:.0f} " + GU() });
    root.append(h3(t("sc_monthly")), chart(SETS.flatMap(s => [line("b_", s, t("sc_today"), PALETTE[0]), line("s_", s, t("sc_scen"), PALETTE[2])]),
      { yaxis: { title: { text: GU() }, gridcolor: "#e4eeec" } }), cap(t("both_sets_note")));
    const bars = [{ type: "bar", x, y: rr.map(r => r ? r.H / 4e6 : null), name: t("sc_added_short"), marker: { color: TEAL }, hovertemplate: "%{y:.2f} TWh" }];
    if (SC) bars.push({ type: "bar", x, y: rr.map(r => r ? (r.R || 0) / 4e6 : null), name: t("sc_res_twh"), hovertemplate: "%{y:.2f} TWh",
      marker: { color: "rgba(224,138,46,0.25)", line: { color: "#E08A2E", width: 1 }, pattern: { shape: "/", fgcolor: "#E08A2E", size: 6, solidity: 0.35 } } });
    root.append(h3(t("sc_energy_chart")), chart([...bars,
      { type: "scatter", mode: "lines", x, y: rr.map(r => r ? r.b_I / 4e6 : null), name: t("sc_imp_today"), line: { color: PALETTE[1], width: 2 }, hovertemplate: "%{y:.2f} TWh" },
      { type: "scatter", mode: "lines", x, y: rr.map(r => r ? r.s_I / 4e6 : null), name: t("sc_imp_scen"), line: { color: PALETTE[1], width: 2, dash: "dash" }, hovertemplate: "%{y:.2f} TWh" }],
      { barmode: "stack", yaxis: { title: { text: "TWh" }, gridcolor: "#e4eeec" } }), cap(t("sc_caveat")));
  }
  return root;
}

// ------------------------------------------------------------------ emission factors (read-only)
async function renderFactors() {
  const F = await getJSON("factors.json"), wide = rows(F.wide), storage = rows(F.storage), prod = selected(rows(F.prod));
  const root = el("div", {}, md(t("factors_short")), linkTo("method", "ef_source_link"), cap(t("fac_readonly")), h2(t("fac_h_ch")), cap(t("fac_ch_caption")));
  const def = (s, mode) => (wide.find(r => r.country === "DEFAULT" && r.mode === mode) || {})[s];
  const pr = {}; for (const r of prod) pr[r.mode] = (pr[r.mode] || 0) + r.mw / 4e6;
  const st = s => { const v = storage.filter(r => r.set === s && state.years.has(r.year)).map(r => r.value); return v.length ? v.reduce((p, q) => p + q, 0) / v.length : null; };
  const body = F.modes.map(mode => { const ch = wide.find(r => r.country === "CH" && r.mode === mode);
    const cell = s => { if (ch && ch[s] !== null && ch[s] !== undefined) return [num(ch[s], 1), (ch.source || "").includes("EU value") ? t("fac_o_eu") : t("fac_o_ch")];
      if (F.storage_modes.includes(mode)) { const v = st(s); return [num(v ?? def(s, mode), 1), t("fac_o_storage")]; }
      return [num(def(s, mode), 1), t("fac_o_default")]; };
    return [tc("MODE", mode), ...cell("lifecycle"), ...cell("direct"), num(pr[mode] || 0, 2)]; });
  root.append(table([t("col_tech"), t("col_lifecycle"), t("fac_origin"), t("col_direct"), t("fac_origin"), t("col_prod_twh")], body, { txtCols: [2, 4] }));
  const sy = [...new Set(storage.map(r => r.year))].filter(y => state.years.has(y)).sort();
  if (sy.length) root.append(el("p", {}, el("strong", {}, t("storage_endo"))),
    table([t("col_year"), ...SETS.map(setLabel)], sy.map(y => [String(y), ...SETS.map(s => num((storage.find(r => r.year === y && r.set === s) || {}).value))])),
    cap(t("storage_endo_caption")));
  root.append(h2(t("fac_h_default")), cap(t("fac_default_caption")),
    table([t("col_tech"), t("col_lifecycle"), t("col_direct"), t("col_source")],
      wide.filter(r => r.country === "DEFAULT").map(r => [tc("MODE", r.mode), num(r.lifecycle, 1), num(r.direct, 1), r.source]), { txtCols: [3] }));
  root.append(h2(t("fac_h_other")), table([t("col_country"), t("col_tech"), t("col_lifecycle"), t("col_direct"), t("col_n"), t("col_years"), t("col_source")],
    wide.filter(r => !["CH", "DEFAULT"].includes(r.country)).map(r => [`${country(r.country)} (${r.country})`, tc("MODE", r.mode),
      num(r.lifecycle, 1), num(r.direct, 1), num(r.n), r.years, r.source]), { scroll: true, txtCols: [1, 6] }));
  return root;
}

// ------------------------------------------------------------------ explanations and assumptions
async function renderMethod() {
  const parts = t("method_text").trim().split("\n### ").map(p => p.includes("\n") ? p.slice(p.indexOf("\n") + 1) : p);
  const root = el("div", {}, h2(t("src_h_ef")), md(parts[1] || ""), md(parts[2] || ""), h2(t("src_h_method")), md(parts[0] || ""),
                  md(t("method_math")), h2(t("src_h_marg")), md(t("marginal_intro")), h2(t("src_h_sc")), md(t("sc_intro")),
                  md(t("sc_options_text")), md(t("sc_res_method")), h2(t("src_h_assumptions")), md(t("limitations_text")), md("- " + t("sc_caveat")),
                  linkTo("refs", "tab_refs"));
  root.append(linkTo("repro", "repl_h"));
  const Q = await getJSON("quality.json"), q = rows(Q.years).filter(r => state.years.has(r.year));
  const maxN = Math.max(...q.map(r => r.n));
  root.append(h2(t("data_quality")), table([t("col_year"), t("q_ch_gen"), t("q_ch_flow"), t("q_deficit"), t("q_unknown"), t("q_zones")],
    q.filter(r => r.n > 0.01 * maxN).map(r => [String(r.year), pct(r.gen, 1), pct(r.flow, 1), pct(r.deficit, 1), pct(r.unk, 1), num(r.zones, 1)])));
  for (const y of [...state.years].sort()) { const n = (Q.notes[String(y)] || {})[state.lang] || []; if (n.length) root.append(cap(`${y}: ${n.join(" · ")}`)); }
  return root;
}

// ------------------------------------------------------------------ references (APA 6th edition)
async function renderRefs() {
  const root = el("div", {}, cap(t("refs_intro")));
  for (const k of ["data", "factors", "method", "policy", "software"]) {
    root.append(h2(t("refs_h_" + k)));
    const ul = el("ul", { class: "refs" });
    for (const r of [...I18N.REFS[k]].sort((p, q) => p.toLowerCase().localeCompare(q.toLowerCase())))
      ul.append(el("li", { html: marked.parseInline(r).replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener">$1</a>') }));
    root.append(ul);
  }
  return root;
}

async function renderRepro() {
  const root = el("div", {}, el("h3", {}, t("repl_h")));
  const left = el("div");
  if (META.replication) left.append(md(t("repl_text", { month: META.replication.month })),
    el("p", {}, el("a", { class: "btn primary", href: META.replication.file, download: "" }, t("repl_link"))));
  else left.append(el("p", { class: "note" }, t("loading")));
  const [c1, c2, c3] = t("repro_cols").split("|");
  const V = META.replication && META.replication.values;
  if (V) {                                       // the numbers both scripts print at the end
    const lab = t("repro_rows").split("|"), S2 = V.scenario || null;
    const val = [V.base.cons.lifecycle, V.base.cons.direct, V.base.marg.lifecycle, V.base.marg.direct,
                 S2 && S2.hydro_twh_winter, S2 && S2.reserve_twh_winter, S2 && S2.cons_gas.lifecycle, S2 && S2.cons_gas.direct,
                 S2 && S2.cons_hvo.lifecycle, S2 && S2.cons_hvo.direct];
    left.append(h3(t("repro_values_h")), md(t("repro_values_text", { month: V.month })),
      table([t("repro_col_script"), t("repro_col_quantity"), t("repro_col_value")],
        lab.map((l, i) => [i < 4 ? "1" : "2", l, val[i] === null || val[i] === undefined ? "–" : num(val[i], 2)])
           .filter((r, i) => i < 4 || S2), { txtCols: [1] }));
  }
  left.append(h3("reproduction.R"), table([c1, c2, c3], t("repro_steps").split(";").map((r, i) => [String(i + 1), ...r.split("|")]), { txtCols: [1, 2] }));
  if (V && V.scenario) left.append(h3("reproduction_scenario.R"),
    table([c1, c2, c3], t("repro2_steps").split(";").map((r, i) => ["S" + (i + 1), ...r.split("|")]), { txtCols: [1, 2] }));
  root.append(el("div", { class: "grid-repro" }, left, el("div", { class: "box" }, el("div", { class: "h" }, t("repro_how_h")), md(t("repro_how")))));
  return root;
}
const RENDER = { intro: renderIntro, overview: renderOverview, explorer: renderExplorer, imports: renderImports,
                 origin: renderOrigin, patterns: renderPatterns, marginal: renderMarginal, scenario: renderScenario,
                 factors: renderFactors, method: renderMethod, refs: renderRefs, repro: renderRepro };

// ------------------------------------------------------------------ start
async function start() {
  [I18N, META] = await Promise.all([getJSON("i18n.json"), getJSON("meta.json")]);
  const q = new URLSearchParams(location.search);
  const want = (q.get("lang") || document.documentElement.lang || navigator.language || "de").slice(0, 2).toLowerCase();
  state.lang = ["de", "fr", "en"].includes(want) ? want : "de";
  state.tab = TABS.includes(q.get("tab")) ? q.get("tab") : "intro";
  state.years = new Set(META.years);
  if (META.scenarios.length && !META.scenarios.some(s => s.twh === state.sc.twh && s.disp === state.sc.disp)) Object.assign(state.sc, {
    twh: META.scenarios[0].twh, disp: META.scenarios[0].disp, rep: META.scenarios[0].rep, red: META.scenarios[0].red });
  document.documentElement.lang = state.lang;
  frame(); render(); syncURL();
}
window.addEventListener("DOMContentLoaded", start);
