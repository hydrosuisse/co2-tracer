"""CO2-eq im Schweizer Stromkonsummix / dans le mix de consommation électrique suisse (DE / FR / EN).

Run:  python -m streamlit run app.py
"""
from __future__ import annotations

import io
import os
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.colors import sample_colorscale

from tracer import analysis as A
from tracer import config
from tracer.i18n import LANGS, Translator
from tracer.i18n_extra import REFS

PAGES = ["intro", "overview", "explorer", "imports", "origin", "patterns", "marginal", "scenario",
         "factors", "method", "refs", "repro"]
# Navigation groups: left pane on wide screens, wrapping rows on small screens (same as the web page).
NAV = [(None, ["intro"]), ("nav_m1", ["overview", "explorer", "imports", "origin", "patterns"]), ("nav_m2", ["marginal"]),
       ("nav_sc", ["scenario"]), ("nav_methods", ["factors", "method", "refs", "repro"])]
METHOD_PAGES = NAV[-1][1]
HEAD = {k: "head_pool" for k in ("overview", "explorer", "imports", "origin", "patterns", "scenario")} | {"marginal": "head_marg"}
SETS = ["lifecycle", "direct"]          # both are always shown: life-cycle solid, direct dashed


def _browser_lang() -> str:
    loc = (st.context.locale or "").lower()
    return "fr" if loc.startswith("fr") else "en" if loc.startswith("en") else "de"


def _norm_lang(v) -> str | None:
    """Accept 'fr', 'FR', 'fr-CH', 'fr_CH' ... from the embedding page."""
    v = (v or "").strip().lower()[:2]
    return v if v in LANGS else None


# Language: ?lang=... from the embedding page (any case, region suffix allowed), else the browser language.
if "lang" not in st.session_state:
    st.session_state["lang"] = _norm_lang(st.query_params.get("lang")) or _browser_lang()
st.set_page_config(page_title=Translator(st.session_state["lang"])("title"), layout="wide")

# Hues derived from the hydrosuisse palette, checked for colour-vision separation (fixed order; colour follows the
# entity, never its rank). Navy marks the main measure.
NAVY, TEAL, MINT = "#00335D", "#007896", "#B9E0D9"
PALETTE = ["#1F5E96", "#E08A2E", "#3E9E72", "#7C5BB0", "#19A7CC", "#B8A520", "#C4577A", "#8A9AA6"]
ORIGIN_COLOR = dict(zip(A.ORIGINS, PALETTE))
TECH_COLOR = dict(zip(A.TECH_GROUPS, PALETTE))
LINE_STYLE = {"direct": "dash", "lifecycle": "solid"}
MEASURE_COLOR = {"cons": NAVY, "prod": "#3E9E72", "marg": "#19A7CC", "stat": "#E08A2E"}
SEQ = [[0, "#E3F2EF"], [0.5, "#3F9BB8"], [1, NAVY]]          # one hue, light -> dark (magnitude)
LOGO = ('<svg width="{s}" height="{s}" viewBox="0 0 46 46" aria-hidden="true">'
        '<path d="M6 34 C 14 34, 16 12, 23 12 S 32 30, 40 30" fill="none" stroke="#B9E0D9" stroke-width="2.4"/>'
        '<circle cx="6" cy="34" r="4.5" fill="#63BC94"/><circle cx="23" cy="12" r="4.5" fill="#19BADE"/>'
        '<circle cx="40" cy="30" r="4.5" fill="#fff"/></svg>')
_LOGO_URI = "data:image/svg+xml;base64," + __import__("base64").b64encode(
    LOGO.format(s=36).replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ').encode()).decode()
BRAND = ('<div style="display:flex;align-items:center;gap:10px;color:#fff;font-weight:700;font-size:1.45rem;'
         f'white-space:nowrap;line-height:1.2"><img src="{_LOGO_URI}" width="36" height="36" alt=""><span>CO<span style="font-size:.65em">₂</span>-'
         '<span style="font-weight:400;color:#B9E0D9">tracer</span></span></div>')

# Page (language-independent key), bound to ?tab=<key> so links can open a page directly.
if "page" not in st.session_state:
    q = st.query_params.get("tab")
    st.session_state["page"] = q if q in PAGES else "intro"


def set_page(k: str) -> None:
    st.session_state["page"] = k
    if k in METHOD_PAGES:
        st.session_state["meth_sub"] = k


def _from_pills(key: str) -> None:
    v = st.session_state.get(key)
    if v == "_methods":
        set_page(st.session_state.get("meth_sub") or "factors")
    elif v:
        set_page(v)


# Wide screens: left pane (layout B). Small screens: the pane is hidden and the groups become wrapping rows of
# buttons below the filters (layout A). Streamlit tags keyed containers with the class st-key-<key>.
st.html("""<style>
.block-container { padding-top: 3rem; }
h2.page { color: #00335D; font-size: 1.5rem; font-weight: 700; margin: .4rem 0 .6rem; padding: 0 0 .5rem;
  border-bottom: 2px solid #00335D; }
[data-testid="stMetricValue"] { font-size: 1.3rem; font-weight: 700; color: #00335D; }
[data-testid="stMetricValue"] div { white-space: normal; overflow: visible; }
section[data-testid="stSidebar"] .stButton button { justify-content: flex-start; width: 100%; padding: 2px 8px;
  min-height: 0; color: #fff; }
section[data-testid="stSidebar"] .stButton button:hover { background: rgba(185,224,217,.16); color: #fff; }
.st-key-navgrp_methods { border-top: 1px solid #4d7193; padding-top: 10px; }
.navlab { font-size: .72rem; letter-spacing: .08em; text-transform: uppercase; color: #B9E0D9; margin: 6px 0 -6px; }
.st-key-mobbar, .st-key-mobnav, .st-key-methsub { display: none; }
.app-title { color: #00335D; font-size: 1.1rem; margin: 0; }
h2, h3 { color: #00335D; }
@media (max-width: 1000px) {
  section[data-testid="stSidebar"], div[data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] { display: none !important; }
  .st-key-mobbar { display: block; background: #00335D; padding: 10px 14px; }
  .st-key-mobnav, .st-key-methsub { display: block; }
  .st-key-desk_title { display: none; }
}
</style>""")
st.html(f"<style>.st-key-nav_{st.session_state['page']} button {{ background: #B9E0D9 !important; color: #00335D !important; }}</style>")
with st.sidebar:
    st.html(BRAND)

# ---------------------------------------------------------------------------- header: title + language (top right)
with st.container(key="mobbar"):
    st.html(BRAND)
head_title, head_lang = st.columns([5, 1], vertical_alignment="center")
lang = head_lang.segmented_control("Sprache · Langue · Language", list(LANGS), required=True, format_func=str.upper,
                                   key="lang", label_visibility="collapsed", width="stretch") or "de"
t = Translator(lang)
page = st.session_state["page"]
with st.sidebar:
    for label, keys in NAV:
        with st.container(key=f"navgrp_{'methods' if label == 'nav_methods' else keys[0]}", gap="small"):
            if label:
                st.html(f'<div class="navlab">{t(label)}</div>')
            for k in keys:
                st.button(t(f"tab_{k}"), key=f"nav_{k}", type="tertiary", on_click=set_page, args=(k,))
st.session_state["_lang_prev"] = lang
GU = {"de": "g CO₂-eq/kWh", "fr": "g CO₂-éq./kWh", "en": "g CO₂-eq/kWh"}[lang]      # unit of intensities
KT = {"de": "kt CO₂-eq", "fr": "kt CO₂-éq.", "en": "kt CO₂-eq"}[lang]               # unit of emissions
with head_title.container(key="desk_title"):
    st.html(f'<p class="app-title">{t("title")}</p>')


def goto(tab_key: str) -> None:
    set_page(tab_key.removeprefix("tab_"))


def link_to(tab_key: str, key: str, label_key: str = "more_in_sources", where=st) -> None:
    where.button(t(label_key), key=key, type="tertiary", icon=":material/info:", on_click=goto, args=(tab_key,))


def set_label(s: str) -> str:
    return t(f"set_{s}")


def fig_layout(fig: go.Figure, y_title: str, height: int = 380) -> go.Figure:
    fig.update_layout(template="plotly_white", height=height, margin=dict(l=10, r=10, t=30, b=10),
                      hovermode="x unified", legend=dict(orientation="h", y=-0.12, yanchor="top", x=0),
                      yaxis_title=y_title, font=dict(size=13), separators={"de": ".'", "fr": ", ", "en": ".,"}[lang])
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#ececec", zeroline=False)
    return fig


# ---------------------------------------------------------------------------- source line and download of charts
from tracer import figexport  # noqa: E402

FIG = {"page": "", "head": "", "n": 0}          # headings seen on this page, to title the downloaded charts
APP_URL = "https://www.hydrosuisse.ch"
SRC_URL = {"entsoe": "https://transparency.entsoe.eu/",
           "swissgrid": "https://www.swissgrid.ch/de/home/operation/grid-data/generation.html",
           "lic": "https://creativecommons.org/licenses/by-sa/4.0/"}


def subheader(text: str, **kw):
    FIG["head"] = text
    return st.subheader(text, **kw)


def header(text: str, **kw):
    FIG["head"] = text
    return st.header(text, **kw)


def h4(text: str):
    FIG["head"] = text
    return st.markdown(f"#### {text}")


def source_line(markdown: bool) -> str:
    def a(href, txt):
        return f"[{txt}]({href})" if markdown else f'<a href="{href}">{txt}</a>'
    return t("src_line", app=a(APP_URL, t("src_app")), entsoe=a(SRC_URL["entsoe"], "ENTSO-E"),
             swissgrid=a(SRC_URL["swissgrid"], "Swissgrid"), factors=a(f"{APP_URL}?tab=factors", t("src_factors")),
             lic=a(SRC_URL["lic"] + "deed." + lang, "CC BY-SA 4.0"))


def show_fig(fig: go.Figure, title: str | None = None, modebar: bool = True, config: dict | None = None) -> None:
    """Chart, then the source line with links and the downloads (PNG, SVG, PDF; 16:9, with title and source)."""
    FIG["n"] += 1
    own = fig.layout.title.text if fig.layout.title and fig.layout.title.text else None
    head = title or " · ".join(x for x in (FIG["head"], own) if x) or FIG["page"]
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": modebar, "displaylogo": False,
                                                  "modeBarButtonsToRemove": ["toImage"], **(config or {})})
    c_src, c_dl = st.columns([5, 2], vertical_alignment="center")
    c_src.caption(source_line(True))
    name = f"co2-tracer_{page}_{figexport.slug(head)}"
    for col, fmt in zip(c_dl.columns(3), ("png", "svg", "pdf")):
        def make(fmt=fmt, fig=fig, head=head):
            try:
                return figexport.render(fig, fmt, head, FIG["page"], source_line(False))
            except figexport.ExportUnavailable as e:
                return f"{t('dl_unavailable')}\n\n{e}".encode()
        col.download_button(fmt.upper(), data=make, file_name=f"{name}.{fmt}",
                            mime={"png": "image/png", "svg": "image/svg+xml", "pdf": "application/pdf"}[fmt],
                            key=f"dl_{page}_{FIG['n']}_{fmt}", type="tertiary", help=t("dl_label"),
                            on_click="ignore")


# ---------------------------------------------------------------------------- data and filters (top of the page)
# The data folder and the ENTSO-E token are never shown: data come from TRACER_DATA (default "data"); downloads run
# from the terminal (python -m tracer.pipeline all, token from the ENTSOE_TOKEN environment variable) or online in
# the GitHub workflow, where the token is a repository secret.
data_dir = Path(os.environ.get("TRACER_DATA", "data"))
years = A.available_years(data_dir)
if not years:
    st.info(t("no_data_info", d=str(data_dir)))
    st.stop()

# ---------------------------------------------------------------------------- daily automatic update
# Once a day (at the first page view after 24 h) a background process fetches new ENTSO-E data and traces the
# changed years (python -m tracer.pipeline update). The token is only read from the ENTSOE_TOKEN variable.
from tracer import update as U  # noqa: E402


def _start_update_if_due() -> str:
    if not os.environ.get("ENTSOE_TOKEN"):
        return "off"
    if (data_dir / U.LOCK_FILE).exists() and not U.due(data_dir):
        return "running"
    if not U.due(data_dir):
        return "idle"
    import subprocess
    import sys
    (data_dir / U.LOCK_FILE).write_text("starting")
    log = open(data_dir / "update.log", "a")
    subprocess.Popen([sys.executable, "-m", "tracer.pipeline", "update", "--data", str(data_dir)],
                     stdout=log, stderr=subprocess.STDOUT, env=os.environ.copy(),
                     cwd=str(Path(__file__).resolve().parent), start_new_session=True)
    return "running"


upd = _start_update_if_due()
_state = U.read_state(data_dir)


def _when(v) -> str:
    return pd.Timestamp(v).tz_convert("Europe/Zurich").strftime("%d.%m.%Y %H:%M") if v else "–"


status = t("data_status", until=_when(_state.get("data_until") or U.data_until(data_dir)), checked=_when(_state.get("last_check")))
if upd == "running":
    status += " · " + t("update_running")
elif upd == "off":
    status = t("update_off") + (" · " + status if _state else "")
st.caption(status)
# results change after an update: the cached tables are keyed on the files' modification times
_results_stamp = str(max((p.stat().st_mtime_ns for p in (data_dir / "results").glob("ch_*.parquet")), default=0))

on_scenario = page == "scenario"
if "_season" not in st.session_state:
    st.session_state["_season"] = "all"
if "_years" not in st.session_state:
    st.session_state["_years"] = list(years)


def _keep(name: str, widget: str) -> None:
    st.session_state[name] = st.session_state[widget]


f_years, f_season = st.columns([2, 3], vertical_alignment="bottom")
show_years = f_years.multiselect(t("years_btn"), years,
                                 default=[y for y in st.session_state["_years"] if y in years] or years,
                                 key="years_w", on_change=_keep, args=("_years", "years_w"))
seasons = ["all", "winter", "summer"]
if on_scenario:            # the scenario is always the winter half-year: no season choice there
    season = st.session_state["_season"]
    f_season.caption(t("season_winter"))
else:
    season = f_season.segmented_control(t("season"), seasons, default=st.session_state["_season"], required=True,
                                        format_func=lambda k: t(f"season_{k}"), key="season_w",
                                        on_change=_keep, args=("_season", "season_w")) or "all"
with st.container(key="mobnav"):
    _mob = [k for _, ks in NAV[:-1] for k in ks] + ["_methods"]
    st.session_state["mob_nav"] = "_methods" if page in METHOD_PAGES else page
    st.pills("Navigation", _mob, key="mob_nav", label_visibility="collapsed", on_change=_from_pills, args=("mob_nav",),
             format_func=lambda k: t("nav_methods") if k == "_methods" else t(f"tab_{k}"))
if not show_years:
    st.stop()

if "ef" not in st.session_state:
    st.session_state.ef = A.default_factor_table()
fac = A.Factors(st.session_state.ef)


@st.cache_data(show_spinner=False)
def load(dd: str, ys: tuple[int, ...], stamp: str = ""):
    return A.load(Path(dd), list(ys)), A.load_origin(Path(dd), list(ys))


@st.cache_data(show_spinner=False)
def derived(dd: str, ys: tuple[int, ...], ef_json: str, stamp: str = ""):
    raw_, _ = load(dd, ys, stamp)
    return A.derive(raw_, A.Factors(pd.read_json(io.StringIO(ef_json))))


with st.spinner(t("loading")):
    raw, origin = load(str(data_dir), tuple(show_years), _results_stamp)
with st.spinner(t("applying")):
    d_all, mef_table, storage_f = derived(str(data_dir), tuple(show_years), st.session_state.ef.to_json(),
                                          _results_stamp)
d = d_all[A.season_mask(d_all.index, season)]
if d.empty:
    st.warning(t("no_data_sel"))
    st.stop()
monthly = A.aggregate(d, "MS")
total = A.aggregate(d, None).iloc[0]
period_label = f"{d.index.min():%d.%m.%Y}–{d.index.max():%d.%m.%Y} · {t(f'season_{season}')}"


def years_label(ys) -> str:
    ys, parts, i = sorted(ys), [], 0
    while i < len(ys):
        j = i
        while j + 1 < len(ys) and ys[j + 1] == ys[j] + 1:
            j += 1
        parts.append(f"{ys[i]}–{ys[j]}" if j > i else str(ys[i]))
        i = j + 1
    return ", ".join(parts)


def top_strip(tot: pd.Series, label: str) -> None:
    """Both factor sets for the Swiss consumption mix, at the top of every data tab."""
    k = st.columns(4)
    k[0].metric(t("top_lc"), f"{tot['int_cons__lifecycle']:.0f} {GU}",
                t("top_prod", v=f"{tot['int_prod__lifecycle']:.0f}"), delta_color="off", delta_arrow="off")
    k[1].metric(t("top_direct"), f"{tot['int_cons__direct']:.0f} {GU}",
                t("top_prod", v=f"{tot['int_prod__direct']:.0f}"), delta_color="off", delta_arrow="off")


def lines_both(fig: go.Figure, x, frame: pd.DataFrame, col: str, name: str, color: str, width: int = 2) -> None:
    for s in SETS:
        fig.add_scatter(x=x, y=frame[col.format(s=s)], name=f"{name} · {t('short_' + s)}",
                        line=dict(color=color, width=width, dash=LINE_STYLE[s]), hovertemplate="%{y:.0f} " + GU)




# ---------------------------------------------------------------------------- introduction
EX_NODES = {  # illustrative example (one hour), GW and g CO2-eq/kWh
    "FR": dict(lat=46.6, lon=2.5, gen=50.0, g=40.0),
    "DE": dict(lat=51.0, lon=10.4, gen=60.0, g=400.0),
    "CH": dict(lat=46.8, lon=8.2, gen=6.0, g=30.0),
    "IT": dict(lat=42.9, lon=12.6, gen=30.0, g=330.0),
}
EX_FLOWS = [("FR", "CH", 3.0), ("DE", "CH", 2.0), ("CH", "IT", 4.0), ("FR", "IT", 2.0)]
EX_VIA = {("FR", "IT"): [(44.6, 6.6)]}                      # draw FR -> IT south of the Alps
EX_NODE_POS = {"FR": "middle left", "DE": "top center", "CH": "middle right", "IT": "bottom center"}
EX_LABEL = {("DE", "CH"): (48.9, 9.6, "middle right"), ("FR", "CH"): (46.9, 5.3, "top center"),
            ("CH", "IT"): (44.9, 10.6, "middle right"), ("FR", "IT"): (44.4, 6.4, "bottom center")}
PX_PER_DEG = 24                                             # approximate map scale at the chosen extent


def _node_size(z: str, step: int, ex: dict) -> float:
    gen = EX_NODES[z]["gen"]
    if z == "CH" and step >= 3:
        gen = ex["ch_T"]
    if z == "IT" and step >= 5:
        gen = ex["it_T"]
    return 14 + 7 * np.sqrt(gen)


def _example() -> dict:
    """Pool rule on the example: pools, intensities and origin shares (computed, not typed in)."""
    ch_in = {"CH": 6.0, "FR": 3.0, "DE": 2.0}
    ch_T = sum(ch_in.values())
    ch_g = (6 * 30 + 3 * 40 + 2 * 400) / ch_T
    exp = 4.0
    share = {k: v / ch_T for k, v in ch_in.items()}
    it_in = {"IT": 30.0, "FR": 2.0 + exp * share["FR"], "CH": exp * share["CH"], "DE": exp * share["DE"]}
    it_T = 30 + exp + 2
    it_g = (30 * 330 + exp * ch_g + 2 * 40) / it_T
    return dict(ch_in=ch_in, ch_T=ch_T, ch_g=ch_g, ch_D=ch_T - exp, exp=exp, share=share, it_in=it_in, it_T=it_T,
                it_g=it_g)


def _icolor(g: float) -> str:
    return sample_colorscale(SEQ, [min(max(g / 400, 0), 1)])[0]


def intro_map(step: int) -> go.Figure:
    ex = _example()
    fig = go.Figure()
    if step >= 2:
        for a, b, gw in EX_FLOWS:
            if (a, b) == ("CH", "IT") and step < 4:
                g_line, col = None, "#9a9a9a"
            else:
                g_line = ex["ch_g"] if a == "CH" else EX_NODES[a]["g"]
                col = _icolor(g_line)
            pts = [(EX_NODES[a]["lat"], EX_NODES[a]["lon"])] + EX_VIA.get((a, b), []) + [(EX_NODES[b]["lat"], EX_NODES[b]["lon"])]
            # stop the line at the edge of the target circle so the arrow head stays visible
            (la1, lo1), (la2, lo2) = pts[-2], pts[-1]
            dist_px = np.hypot((lo2 - lo1) * PX_PER_DEG, (la2 - la1) * PX_PER_DEG * 1.45)
            f = max(0.3, 1 - (_node_size(b, step, ex) / 2 + 6) / dist_px)
            pts[-1] = (la1 + f * (la2 - la1), lo1 + f * (lo2 - lo1))
            lats, lons = [p[0] for p in pts], [p[1] for p in pts]
            label = f"{gw:.0f} GW" + (f" · {g_line:.0f} g" if g_line is not None and step >= 4 else "")
            fig.add_scattergeo(lat=lats, lon=lons, mode="lines+markers", showlegend=False, hoverinfo="skip",
                               line=dict(width=1.5 + 1.6 * gw, color=col),
                               marker=dict(symbol="arrow", angleref="previous", size=[0] * (len(pts) - 1) + [18],
                                           color=col))
            ll, lo, pos = EX_LABEL[(a, b)]
            fig.add_scattergeo(lat=[ll], lon=[lo], mode="text", text=[f"<b>{label}</b>"], showlegend=False,
                               hoverinfo="skip", textfont=dict(size=13, color=NAVY), textposition=pos)
    lats, lons, sizes, cols, texts, hov = [], [], [], [], [], []
    for z, n in EX_NODES.items():
        g, gen, extra = n["g"], n["gen"], ""
        if z == "CH" and step >= 3:
            g, gen, extra = ex["ch_g"], ex["ch_T"], " (Pool)"
        if z == "IT" and step >= 5:
            g, gen, extra = ex["it_g"], ex["it_T"], " (Pool)"
        lats.append(n["lat"])
        lons.append(n["lon"])
        sizes.append(_node_size(z, step, ex))
        cols.append(g)
        texts.append(f"<b>{t.country(z)}</b><br>{gen:.0f} GW{extra} · {g:.0f} g")
        hov.append(f"{t.country(z)}: {gen:.0f} GW{extra}, {g:.0f} {GU}")
    fig.add_scattergeo(lat=lats, lon=lons, mode="markers+text", text=texts,
                       textposition=[EX_NODE_POS[z] for z in EX_NODES],
                       hovertext=hov, hoverinfo="text", showlegend=False, textfont=dict(size=12, color=NAVY),
                       marker=dict(size=sizes, color=cols, cmin=0, cmax=400, colorscale=SEQ, opacity=0.9,
                                   line=dict(width=2, color="white"),
                                   colorbar=dict(title=t("intensity_legend"), thickness=12, len=0.6)))
    fig.update_geos(scope="europe", projection_type="mercator", lataxis_range=[40.5, 53.5], lonaxis_range=[-2.5, 17.5],
                    showcountries=True, countrycolor="#bdbdbd", showcoastlines=True, coastlinecolor="#bdbdbd",
                    showland=True, landcolor="#F7FAF9", showocean=True, oceancolor="#EAF4F7", showframe=False,
                    resolution=50)
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=0, b=0), template="plotly_white")
    return fig


def pool_bars(step: int) -> go.Figure | None:
    ex = _example()
    rows = []                                                       # (label, {origin: GW})
    if step == 3:
        rows = [(f"{t.country('CH')} · Pool", ex["ch_in"])]
    elif step == 4:
        rows = [(t("consumed_in", c=t.country("CH")), {k: v * ex["ch_D"] for k, v in ex["share"].items()}),
                (t("exported_to", c=t.country("IT")), {k: v * ex["exp"] for k, v in ex["share"].items()})]
    elif step >= 5:
        rows = [(f"{t.country('IT')} · Pool", ex["it_in"])]
    if not rows:
        return None
    fig = go.Figure()
    for o in ["CH", "FR", "DE", "IT"]:
        ys = [r[0] for r in rows]
        xs = [r[1].get(o, 0.0) for r in rows]
        if sum(xs) == 0:
            continue
        fig.add_bar(y=ys, x=xs, orientation="h", name=t.country(o), marker_color=ORIGIN_COLOR.get(o, "#9a9a9a"),
                    marker_line=dict(color="white", width=2), hovertemplate=f"{t.country(o)}: %{{x:.2f}} GW<extra></extra>",
                    text=[f"{x:.1f}" if x > 0.4 else "" for x in xs], textposition="inside")
    fig.update_layout(barmode="stack", bargap=0.35, hovermode="y unified")
    fig = fig_layout(fig, "", 150 + 70 * len(rows))
    fig.update_layout(legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0), margin=dict(t=40, b=30))
    fig.update_yaxes(autorange="reversed")
    return fig


def merit_chart() -> go.Figure:
    names = t("merit_techs").split("|")
    caps = [25, 10, 15, 12, 20, 4]          # GW, schematic
    cost = [3, 12, 45, 70, 95, 160]         # EUR/MWh, schematic
    demand = 68
    left = np.cumsum([0] + caps[:-1])
    marg = int(np.searchsorted(np.cumsum(caps), demand))
    fig = go.Figure()
    for i, (nm, c, k, x0) in enumerate(zip(names, caps, cost, left)):
        fig.add_bar(x=[x0 + c / 2], y=[k], width=[c], name=nm, marker_color=PALETTE[i], showlegend=False,
                    marker_line=dict(color="white", width=2), opacity=1.0 if i <= marg else 0.35,
                    text=[nm.replace(", ", ",<br>")], textposition="outside", cliponaxis=False,
                    textfont=dict(size=11, color=NAVY),
                    hovertemplate=f"{nm}: {c} GW · {k} €/MWh<extra></extra>")
    fig.add_vline(x=demand, line=dict(color=NAVY, width=2, dash="dash"),
                  annotation_text=t("merit_demand"), annotation_position="top")
    fig.add_hline(y=cost[marg], line=dict(color="#5a5a5a", width=1.5, dash="dot"),
                  annotation_text=t("merit_price"), annotation_position="top left")
    fig.update_layout(bargap=0, hovermode="closest", uniformtext=dict(minsize=9, mode="show"))
    fig = fig_layout(fig, t("merit_y"), 420)
    fig.update_layout(margin=dict(t=50, b=10))
    fig.update_xaxes(title=t("merit_x"), range=[0, sum(caps)])
    fig.update_yaxes(range=[0, 200])
    return fig


def _step_move(delta: int) -> None:
    st.session_state["intro_step"] = int(min(6, max(1, (st.session_state.get("intro_step") or 1) + delta)))


def render_intro():
    st.markdown(t("intro_text"))
    subheader(t("intro_pool_h"))
    titles = t("step_titles").split("|")
    if "intro_step" not in st.session_state:
        st.session_state["intro_step"] = 1
    st.segmented_control(t("intro_step"), list(range(1, 7)), key="intro_step", required=True,
                         format_func=lambda k: f"{k} · {titles[k - 1]}", label_visibility="collapsed")
    step = int(st.session_state["intro_step"] or 1)
    left, right = st.columns([3, 2], gap="large")
    with left:
        show_fig(intro_map(step), f"{t('intro_step')} {step} · {titles[step - 1]}", modebar=False,
                 config={"scrollZoom": False, "topojsonURL": "app/static/topojson/"})
    with right:
        h4(f"{t('intro_step')} {step} · {titles[step - 1]}")
        st.markdown(t(f"step_text_{step}"))
        with st.container(border=True):
            st.html(f'<div style="background:#00335D;color:#fff;font-size:.78rem;letter-spacing:.08em;'
                    f'text-transform:uppercase;padding:4px 10px;margin:-1rem -1rem 0 -1rem">{t("calc_h")}</div>')
            st.markdown(t(f"step_calc_{step}"))
        fb = pool_bars(step)
        if fb is not None:
            st.caption(t("pool_bar_title"))
            show_fig(fb, t("pool_bar_title"), modebar=False)
        b1, b2 = st.columns(2)
        b1.button(t("intro_prev"), on_click=_step_move, args=(-1,), disabled=step == 1, width="stretch",
                  icon=":material/arrow_back:")
        b2.button(t("intro_next"), on_click=_step_move, args=(1,), disabled=step == 6, width="stretch",
                  icon=":material/arrow_forward:", type="primary")
        if step == 6:
            link_to("tab_method", "link_intro_method")
    st.caption(t("intro_example_note"))

    subheader(t("intro_merit_h"))
    c1, c2 = st.columns([2, 3], gap="large")
    c1.markdown(t("intro_merit_text"))
    c2.plotly_chart(merit_chart(), width="stretch", config={"displayModeBar": False})
    c2.caption(t("merit_caption"))


# ---------------------------------------------------------------------------- overview
def render_overview():
    k = st.columns(4)
    for i, s in enumerate(SETS):
        k[i].metric(t("kpi_cons", set=set_label(s)), f"{total[f'int_cons__{s}']:.0f} {GU}",
                    t("kpi_prod", v=f"{total[f'int_prod__{s}']:.0f}"), delta_color="off", delta_arrow="off")
    k[2].metric(t("kpi_imp"), f"{total['imp_consumed'] / total['D']:.0%}",
                t("kpi_of", a=f"{total['imp_consumed'] / 4e6:.1f}", b=f"{total['D'] / 4e6:.1f}"),
                delta_color="off", delta_arrow="off")
    k[3].metric(t("kpi_reexp"), f"{total['imp_reexported'] / total['I']:.0%}",
                t("kpi_of_imported", a=f"{total['imp_reexported'] / 4e6:.1f}", b=f"{total['I'] / 4e6:.1f}"),
                delta_color="off", delta_arrow="off")

    subheader(t("monthly_int"))
    fig = go.Figure()
    for m in ("cons", "prod", "marg", "stat"):
        lines_both(fig, monthly.index, monthly, f"int_{m}__{{s}}", t("m_" + m), MEASURE_COLOR[m])
    show_fig(fig_layout(fig, GU))
    st.caption(t("both_sets_note") + " " + t("overview_caption"))

    loc = d.copy()
    loc.index = loc.index.tz_convert("Europe/Zurich")
    by = loc.groupby(A.winter_label(loc.index) if season == "winter" else loc.index.year).sum()
    by = A.add_ratios(by[by["D"] > 0.01 * by["D"].max()])   # drop slivers at the year edges
    tbl = pd.DataFrame({
        t("col_cons_twh"): by["D"] / 4e6, t("col_prod_twh"): by["prod"] / 4e6,
        t("col_imp_twh"): by["I"] / 4e6, t("col_impcons_twh"): by["imp_consumed"] / 4e6,
        t("col_impreexp_twh"): by["imp_reexported"] / 4e6, t("col_exp_twh"): by["E"] / 4e6,
        **{t("col_cons_int", s=t(f"short_{s}")): by[f"int_cons__{s}"] for s in SETS},
        **{t("col_prod_int", s=t(f"short_{s}")): by[f"int_prod__{s}"] for s in SETS},
        **{t("col_em_kt", s=t(f"short_{s}")): by[f"em_cons__{s}"] / 4e6 for s in SETS},
    })
    tbl.index.name = t("col_winter") if season == "winter" else t("col_year")
    whole = [c for c in tbl if "kWh" in c or "kt" in c]
    st.dataframe(tbl.style.format("{:.1f}").format("{:.0f}", subset=whole), width="stretch")


# ---------------------------------------------------------------------------- 15-min explorer
def render_explorer():
    top_strip(total, period_label)
    c1, c2 = st.columns([2, 1])
    last = d.index.max().tz_convert("Europe/Zurich").date()
    rng = c1.date_input(t("period"), (last - pd.Timedelta(days=6), last),
                        min_value=d.index.min().date(), max_value=last, format="DD.MM.YYYY")
    stack_by = c2.radio(t("split_by"), ["origin", "tech"], horizontal=True,
                        format_func=lambda k: t("by_origin") if k == "origin" else t("by_tech"))
    if not (isinstance(rng, tuple) and len(rng) == 2):
        return
    a = pd.Timestamp(rng[0], tz="Europe/Zurich")
    b = min(pd.Timestamp(rng[1], tz="Europe/Zurich") + pd.Timedelta(days=1), a + pd.Timedelta(days=31))
    w = A.aggregate(d[(d.index >= a) & (d.index < b)], "15min")
    if w.empty:
        st.info(t("no_data_period"))
        return
    fig = go.Figure()
    keys = A.ORIGINS if stack_by == "origin" else list(A.TECH_GROUPS)
    for key in keys:
        col = f"cons_origin__{key}" if stack_by == "origin" else f"cons_tech__{key}"
        if w[col].abs().sum() == 0:
            continue
        color = ORIGIN_COLOR[key] if stack_by == "origin" else TECH_COLOR[key]
        name = t.country(key) if stack_by == "origin" else t.group(key)
        fig.add_scatter(x=w.index, y=w[col], stackgroup="c", mode="lines", line=dict(width=0.5, color="white"),
                        fillcolor=color, name=name, hovertemplate="%{y:,.0f} MW")
    show_fig(fig_layout(fig, t("mw_consumed"), 360))

    fig2 = go.Figure()
    for m in ("cons", "prod", "marg", "stat"):
        lines_both(fig2, w.index, w, f"int_{m}__{{s}}", t("m_" + m), MEASURE_COLOR[m])
    show_fig(fig_layout(fig2, GU, 340))
    st.caption(t("both_sets_note"))

    fig3 = go.Figure()
    fig3.add_scatter(x=w.index, y=w["I"], name=t("imports"), line=dict(color=PALETTE[1], width=2))
    fig3.add_scatter(x=w.index, y=-w["E"], name=t("exports_neg"), line=dict(color=PALETTE[0], width=2))
    fig3.add_scatter(x=w.index, y=w["imp_reexported"], name=t("reexp_pooled"),
                     line=dict(color=PALETTE[6], width=2, dash="dot"))
    show_fig(fig_layout(fig3, "MW", 280))
    with st.expander(t("table_download")):
        st.dataframe(w, width="stretch", height=250)
        st.download_button(t("download_period"), w.to_csv().encode(), "ch_15min.csv")


# ---------------------------------------------------------------------------- imports
def render_imports():
    top_strip(total, period_label)
    st.markdown(t("imports_intro"))
    fig = go.Figure()
    for nb in config.SWISS_NEIGHBOURS:
        if f"imp_cons__{nb}" not in monthly:
            continue
        fig.add_bar(x=monthly.index, y=monthly[f"imp_cons__{nb}"] / 4e6, name=f"{t.country(nb)} · {t('consumed')}",
                    marker_color=ORIGIN_COLOR[nb], hovertemplate="%{y:.2f} TWh")
    fig.add_bar(x=monthly.index, y=monthly["imp_reexported"] / 4e6, name=t("all_borders_reexp"),
                marker_color="#c9c9c9", hovertemplate="%{y:.2f} TWh")
    fig.update_layout(barmode="stack", bargap=0.15)
    show_fig(fig_layout(fig, t("twh_month")))

    fig = go.Figure()
    fig.add_scatter(x=monthly.index, y=monthly["imp_consumed"] / monthly["D"], name=t("share_cons_imports"),
                    line=dict(color=PALETTE[1], width=2), hovertemplate="%{y:.0%}")
    fig.add_scatter(x=monthly.index, y=monthly["imp_reexported"] / monthly["I"], name=t("share_imp_reexp"),
                    line=dict(color=PALETTE[6], width=2), hovertemplate="%{y:.0%}")
    fig.add_scatter(x=monthly.index, y=monthly["transit_swissgrid"] / monthly["I"], name=t("ref_swissgrid"),
                    line=dict(color="#8c8c8c", width=2, dash="dot"), hovertemplate="%{y:.0%}")
    fig.update_yaxes(tickformat=".0%", rangemode="tozero")
    show_fig(fig_layout(fig, t("share")))
    st.caption(t("imports_caption"))

    rows = []
    for nb in config.SWISS_NEIGHBOURS:
        if f"imp_cons__{nb}" in total:
            imp = total[f"imp_cons__{nb}"] + total[f"imp_reexp__{nb}"]
            rows.append({t("col_border"): t.country(nb), t("col_imp_twh"): imp / 4e6,
                         t("col_cons_ch_twh"): total[f"imp_cons__{nb}"] / 4e6,
                         t("col_reexp_twh"): total[f"imp_reexp__{nb}"] / 4e6, t("col_exp_twh"): total[f"exp__{nb}"] / 4e6})
    st.dataframe(pd.DataFrame(rows).set_index(t("col_border")).style.format("{:.2f}"), width="stretch")


# ---------------------------------------------------------------------------- origin
def render_origin():
    top_strip(total, period_label)
    oe = A.origin_emissions(origin[origin.year.isin(show_years)], fac, season, storage_f)
    st.markdown(t("origin_intro"))
    by_country = oe.groupby("origin")["kt__lifecycle"].sum().sort_values(ascending=False)
    top = by_country.head(9).index.tolist()
    oe["origin_g"] = np.where(oe.origin.isin(top), oe.origin, "ZZ_OTHER")
    order = [o for o in top] + (["ZZ_OTHER"] if (oe["origin_g"] == "ZZ_OTHER").any() else [])
    label = lambda o: t("other") if o == "ZZ_OTHER" else t.country(o)  # noqa: E731
    named = {o: PALETTE[i] for i, o in enumerate(config.ORIGIN_GROUPS)}
    grey = ["#5a5a5a", "#7a7a7a", "#9a9a9a", "#b5b5b5", "#cdcdcd"]
    colors, gi = {}, 0
    for o in order:
        if o in named:
            colors[o] = named[o]
        else:
            colors[o], gi = grey[min(gi, len(grey) - 1)], gi + 1
    cols = st.columns(2)
    ymax = max(oe.groupby("year")[f"kt__{s}"].sum().max() for s in SETS) * 1.05
    for col, s in zip(cols, SETS):
        pivot = oe.pivot_table(index="year", columns="origin_g", values=f"kt__{s}", aggfunc="sum").fillna(0)
        fig = go.Figure()
        for o in [o for o in order if o in pivot]:
            fig.add_bar(x=pivot.index.astype(str), y=pivot[o], name=label(o), marker_color=colors[o],
                        hovertemplate=f"{label(o)}: %{{y:,.0f}} {KT}", showlegend=(s == "lifecycle"))
        fig.update_layout(barmode="stack", bargap=0.25, title=dict(text=set_label(s), x=0, font=dict(size=14)))
        fig = fig_layout(fig, t("kt_year", s=t("short_" + s)), 420)
        fig.update_yaxes(range=[0, ymax])                       # same scale, so the two can be compared
        col.plotly_chart(fig, width="stretch")
    st.caption(t("origin_caption"))

    c1, c2 = st.columns(2)
    for col, s in zip((c1, c2), SETS):
        tech = oe.groupby(["origin_g", "group"])[f"kt__{s}"].sum().unstack(fill_value=0)
        tech = tech.loc[[o for o in order if o in tech.index]]
        tech.index = [label(o) for o in tech.index]
        tech.columns = [t.group(g) for g in tech.columns]
        tech.index.name = t("col_origin")
        col.markdown(f"**{t('origin_by_tech')} · {set_label(s)}**")
        col.dataframe(tech.style.format("{:,.0f}"), width="stretch")
    en = oe.groupby("origin_g")["mwh"].sum() / 1e6
    et = pd.DataFrame({t("col_cons_ch_twh"): en,
                       **{f"{KT} · {t('short_' + s)}": oe.groupby("origin_g")[f"kt__{s}"].sum() for s in SETS},
                       **{f"{GU} · {t('short_' + s)}": oe.groupby("origin_g")[f"kt__{s}"].sum() / en for s in SETS}})
    et = et.loc[[o for o in order if o in et.index]]
    et.index = [label(o) for o in et.index]
    et.index.name = t("col_origin")
    st.markdown(f"**{t('origin_energy')}**")
    st.dataframe(et.style.format("{:,.1f}"), width="stretch")


# ---------------------------------------------------------------------------- patterns
def render_patterns():
    top_strip(total, period_label)
    months = t.months()
    hms = {}
    for s in SETS:
        loc = d[[f"em_cons__{s}", "D"]].copy()
        loc.index = loc.index.tz_convert("Europe/Zurich")
        g = loc.groupby([loc.index.month, loc.index.hour]).sum()
        hms[s] = (g[f"em_cons__{s}"] / g["D"]).unstack()
    zmax = max(np.nanmax(h.values) for h in hms.values())
    cols = st.columns(2)
    for col, s in zip(cols, SETS):
        hm = hms[s]
        fig = go.Figure(go.Heatmap(z=hm.values, x=hm.columns, y=[months[m - 1] for m in hm.index], xgap=2, ygap=2,
                                   zmin=0, zmax=zmax, colorscale=SEQ, colorbar=dict(title=GU),
                                   hovertemplate="%{y} %{x}:00 · %{z:.0f} " + GU + "<extra></extra>"))
        fig.update_xaxes(title=t("hour_local"), dtick=3)
        fig.update_yaxes(autorange="reversed")
        fig.update_layout(title=dict(text=set_label(s), x=0, font=dict(size=14)))
        col.plotly_chart(fig_layout(fig, "", 420), width="stretch")

    fig = go.Figure()
    for s in SETS:
        srt = (d[f"em_cons__{s}"] / d["D"].where(d["D"] > 0)).dropna().sort_values(ascending=False).to_numpy()
        fig.add_scatter(x=np.linspace(0, 100, len(srt)), y=srt, name=set_label(s),
                        line=dict(color=PALETTE[0], width=2, dash=LINE_STYLE[s]),
                        hovertemplate="%{x:.0f} % · %{y:.0f} " + GU + "<extra></extra>")
    fig.update_xaxes(title=t("pct_intervals"))
    show_fig(fig_layout(fig, t("sorted_int"), 300))


# ---------------------------------------------------------------------------- marginal
def render_marginal():
    top_strip(total, period_label)
    st.markdown(t("marg_short"))
    link_to("tab_intro", "link_marg_intro", "intro_merit_h")
    fig = go.Figure()
    for m in ("cons", "marg", "stat"):
        lines_both(fig, monthly.index, monthly, f"int_{m}__{{s}}", t("m_" + m), MEASURE_COLOR[m])
    show_fig(fig_layout(fig, GU))
    st.caption(t("both_sets_note") + " " + t("marg_caption"))

    st.markdown(f"**{t('mef_table')}**")
    if not mef_table.empty:
        mt = mef_table[mef_table["year"].isin(show_years)].copy()
        if season != "all":
            mt = mt[mt["season"] == season]
        mt["neighbour"] = mt["neighbour"].map(t.country)
        se_order = [x for x in ("winter", "summer") if x in set(mt["season"])]
        mt["season"] = mt["season"].map(t)
        piv = mt.pivot_table(index=["neighbour", "year"], columns=["set", "season", "level"], values="mef")
        order_cols = [(s, t(se), lv) for s in SETS for se in se_order for lv in ("low", "mid", "high")
                      if (s, t(se), lv) in piv.columns]
        piv = piv[order_cols]
        piv.columns = [f"{t('short_' + s)} · {se_} · {t(lv)}" for s, se_, lv in piv.columns]
        piv.index.names = [t("neighbour"), t("col_year")]
        st.dataframe(piv.style.format("{:.0f}", na_rep="–"), width="stretch")
        r2 = mt.groupby("neighbour")["r2"].median()
        st.caption(t("mef_table_caption") + "  R² (Median): " + ", ".join(f"{k} {v:.2f}" for k, v in r2.items()))

    rows = {}
    for nb in config.SWISS_NEIGHBOURS:
        if f"mcat__{nb}" in raw:
            mc = raw.loc[d.index, f"mcat__{nb}"].astype(int)
            imp = raw.loc[d.index, f"imp__{nb}"]
            lab = mc.map(lambda c: t.cat(config.CATEGORIES[c]) if c >= 0 else t("avg_mix_fallback"))
            rows[t.country(nb)] = imp.groupby(lab).sum() / imp.sum()
    st.markdown(f"**{t('merit_share')}**")
    st.dataframe(pd.DataFrame(rows).fillna(0).style.format("{:.0%}"), width="stretch")


# ---------------------------------------------------------------------------- scenario (winter half-year only)
@st.cache_data(show_spinner=False)
def load_scenario(out: str, ys: tuple[int, ...], ef_json: str, stamp: str = ""):
    out = Path(out)
    raw_s = A.load(out, list(ys))
    scen_, _, _ = A.derive(raw_s, A.Factors(pd.read_json(io.StringIO(ef_json))))
    changes_ = pd.concat([pd.read_parquet(out / "results" / f"changes_{y}.parquet") for y in ys]).sort_index()
    changes_ = changes_[~changes_.index.duplicated()]
    return scen_, changes_, A.load_zones(out, list(ys)), pd.read_parquet(out / "dispatch_summary.parquet")


def _has_prices(ys) -> bool:
    return any((data_dir / "raw" / "price" / f"CH_{y}.parquet").exists() for y in ys)


def _monthly_full(frame: pd.DataFrame) -> pd.DataFrame:
    """Monthly aggregate with summer months present but empty, so lines break between winters."""
    m = A.aggregate(frame, "MS")
    if m.empty:
        return m
    full = pd.date_range(m.index.min(), m.index.max(), freq="MS", tz=m.index.tz)
    return m.reindex(full)


def _winters_text(index: pd.DatetimeIndex) -> str:
    """'2023/24 (nur Jan.–März), 2024/25, …' for the winter quarter-hours in index."""
    loc = index.tz_convert("Europe/Zurich")
    key = np.where(loc.month >= 10, loc.year, loc.year - 1)
    months = t.months()
    parts = []
    for k in sorted(set(key)):
        ms = sorted(set(loc.month[key == k]), key=lambda m: (m < 10, m))
        lab = f"{k}/{str(k + 1)[2:]}"
        if len(ms) < 6:
            lab += f" ({t('sc_eu_partial', m=months[ms[0] - 1] + '–' + months[ms[-1] - 1])})"
        parts.append(lab)
    return ", ".join(parts)


def render_scenario():
    from tracer import scenario as S
    wmask = A.season_mask(d_all.index, "winter")
    dw = d_all[wmask]
    if dw.empty:
        st.warning(t("no_data_sel"))
        return
    st.caption(t("winter_only_note"))
    top_strip(A.aggregate(dw, None).iloc[0],
              f"{dw.index.min():%d.%m.%Y}–{dw.index.max():%d.%m.%Y} · {t('season_winter')}")
    st.markdown(t("sc_short"))

    sc_twh = st.number_input(t("sc_twh"), 0.0, 10.0, 2.0, 0.1, width=320)
    n_q = 182 * 24                                              # hours in a winter half-year
    mw_flat = f"{sc_twh * 1e6 / n_q:,.0f}".replace(",", {"de": "'", "fr": "\u202f", "en": ","}[lang])

    def toggle(label_key: str, what_key: str, options: list[str], fmt, key: str) -> str:
        c1, c2 = st.columns([2, 3], gap="large", vertical_alignment="top")
        with c1:
            v = st.radio(t(label_key), options, format_func=fmt, key=key)
        with c2:
            st.markdown(t(what_key))
            extra = {"twh": f"{sc_twh:g}", "mw": mw_flat} if v == "flat" else {}
            st.caption(t(f"sc_opt_{v}", **extra))
        return v

    st.divider()
    sc_disp = toggle("sc_disp", "sc_disp_what", ["flat", "net_imports", "import_co2", "price"],
                     lambda k: t(f"sc_{k}"), "sc_disp_w")
    st.divider()
    sc_rep = toggle("sc_replace", "sc_rep_what", ["imports", "domestic_first"],
                    lambda k: t("sc_rep_imports") if k == "imports" else t("sc_rep_domestic"), "sc_rep_w")
    st.divider()
    sc_red = toggle("sc_redispatch", "sc_red_what", ["merit", "average"], lambda k: t(f"sc_red_{k}"), "sc_red_w")
    st.divider()
    mw = f"{S.STORAGE_TURBINE_MW:,.0f}".replace(",", {"de": "'", "fr": "\u202f", "en": ","}[lang])
    st.caption(t("sc_cap_info", mw=mw))
    go_run = st.button(t("sc_run"), type="primary")
    with st.expander(t("sc_options_h"), icon=":material/help:"):
        st.markdown(t("sc_options_text"))

    if go_run:
        settings = S.Settings(float(sc_twh), sc_disp, float(S.STORAGE_TURBINE_MW), sc_rep, 0.0, sc_red)
        if sc_disp == "price" and not _has_prices(show_years):
            st.error(t("sc_price_missing"))
            return
        out = S.scenario_dir(data_dir, settings)
        def _fresh(y: int) -> bool:
            p, b = out / "results" / f"ch_{y}.parquet", data_dir / "results" / f"ch_{y}.parquet"
            return p.exists() and p.stat().st_mtime >= b.stat().st_mtime
        done = all(_fresh(y) for y in show_years)
        if not done:
            if not all((data_dir / "raw" / "gen" / f"CH_{y}.parquet").exists() for y in show_years):
                st.error(t("sc_need_raw"))
                return
            bar = st.progress(0.0, text=t("sc_stage_baseline"))

            def stage(f: float, lab: str) -> None:
                txt = {"baseline": t("sc_stage_baseline"), "dispatch": t("sc_stage_dispatch")}.get(
                    lab, t("sc_stage_year", y=lab))
                bar.progress(min(max(f, 0.0), 1.0), text=f"{txt} · {f:.0%}")
            try:
                S.run(data_dir, list(show_years), settings, progress=stage)
            except ValueError:
                st.error(t("sc_price_missing"))
                return
            bar.empty()
        st.session_state.sc_settings = settings
    if "sc_settings" not in st.session_state:
        st.info(t("sc_press_run"))
        return

    out = S.scenario_dir(data_dir, st.session_state.sc_settings)
    if not all((out / "results" / f"ch_{y}.parquet").exists() for y in show_years):
        st.info(t("sc_press_run"))
        return
    scen_all, changes, zones_s, summary = load_scenario(str(out), tuple(show_years), st.session_state.ef.to_json(),
                                                          str(max(((out / "results" / f"ch_{y}.parquet").stat().st_mtime_ns
                                                                   for y in show_years), default=0)))
    zones_b = A.load_zones(data_dir, list(show_years))
    unplaced = summary["unplaced_twh"].abs().sum() if not summary.empty else 0
    if unplaced > 0.01:
        st.warning(f"{t('sc_unplaced')}: {unplaced:.2f}")

    # --- Switzerland: winter consumption mix today vs scenario
    base_tot = A.aggregate(dw, None).iloc[0]
    scen_tot = A.aggregate(scen_all.loc[dw.index], None).iloc[0]
    cols = st.columns(4)
    for i, s_ in enumerate(SETS):
        b, n = base_tot[f"int_cons__{s_}"], scen_tot[f"int_cons__{s_}"]
        cols[i].metric(t("sc_kpi", set=set_label(s_)), f"{n:.0f} {GU}",
                       t("sc_kpi_delta", d=f"{n - b:+.1f}", b=f"{b:.0f}"), delta_color="inverse")

    # --- energy balance per winter (and summer, only if water is held back)
    h4(f"{t('sc_balance_winter')}")
    winter_m, summer_m, key = S._season_keys(changes.index)
    lab = np.where(winter_m, [f"{k}/{str(k + 1)[2:]}" for k in key], [f"{t('summer')} {k}" for k in key])
    dI = sum(changes[c] for c in changes if c.startswith("dI__"))
    dE = sum(changes[c] for c in changes if c.startswith("dE__"))
    dG = sum(changes[c] for c in changes if c.startswith("dG__"))
    frame = pd.DataFrame({"lab": lab, "H": changes["H"], "dI": dI, "dE": dE, "dG": dG,
                          "dom": changes["displaced_ch"]}, index=changes.index)
    g = frame.groupby("lab").sum() / 4e6
    g = g[g["H"].abs() > 1e-6]
    bal = pd.DataFrame({t("sc_added"): g["H"], t("sc_imp_avoided"): -g["dI"], t("sc_exp_added"): g["dE"],
                        t("sc_dom_displaced"): g["dom"], t("sc_gen_abroad"): g["dG"]})
    bal.index.name = t("sc_season")
    st.dataframe(bal.style.format("{:.2f}"), width="stretch")

    # --- every country, winter months: attributed (consumption) vs physical (generation) change
    if zones_b.empty or zones_s.empty:
        st.info(t("sc_need_baseline_zones"))
    else:
        h4(f"{t('sc_europe')}")
        st.markdown(t("sc_eu_explain"))
        st.markdown(f"**{t('sc_eu_period', w=_winters_text(dw.index))}**")

        def agg(z):
            z = z[z.month.isin(S.WINTER_MONTHS)]
            return z.groupby("zone")[["cons_mwh"] + [f"em_{k}_{s}_t" for k in ("cons", "gen") for s in SETS]].sum()
        zb, zs = agg(zones_b), agg(zones_s)
        eu = pd.DataFrame({"cons": zb["cons_mwh"] / 1e6})
        for s in SETS:
            eu[f"int_b_{s}"] = zb[f"em_cons_{s}_t"] / zb["cons_mwh"].where(zb["cons_mwh"] > 0) * 1000
            eu[f"int_s_{s}"] = zs[f"em_cons_{s}_t"] / zs["cons_mwh"].where(zs["cons_mwh"] > 0) * 1000
            eu[f"d_int_{s}"] = eu[f"int_s_{s}"] - eu[f"int_b_{s}"]
            eu[f"d_cons_{s}"] = (zs[f"em_cons_{s}_t"] - zb[f"em_cons_{s}_t"]) / 1000
            eu[f"d_gen_{s}"] = (zs[f"em_gen_{s}_t"] - zb[f"em_gen_{s}_t"]) / 1000
        eu = eu.dropna(subset=["int_b_lifecycle"])
        k = st.columns(4)
        for i, s in enumerate(SETS):
            k[2 * i].metric(f"{t('sc_eu_total')} · {t('short_' + s)}", f"{eu[f'd_gen_{s}'].sum():,.0f} {KT}",
                            delta=t("sc_eu_check", c=f"{eu[f'd_cons_{s}'].sum():,.0f}"), delta_color="off",
                            delta_arrow="off")
            k[2 * i + 1].metric(f"{t('sc_ch_attr')} · {t('short_' + s)}",
                                f"{eu.loc['CH', f'd_cons_{s}']:,.0f} {KT}" if "CH" in eu.index else "–",
                                delta=f"{t('sc_rest_attr')}: {eu.drop(index='CH', errors='ignore')[f'd_cons_{s}'].sum():,.0f} {KT}",
                                delta_color="off", delta_arrow="off")
        top = eu.reindex(eu["d_cons_lifecycle"].abs().sort_values(ascending=False).index).head(15)
        c1, c2 = st.columns(2)
        for col, s in zip((c1, c2), SETS):
            fig = go.Figure()
            fig.add_bar(y=[t.country(z) for z in top.index], x=top[f"d_cons_{s}"], orientation="h", name=t("sc_d_attr"),
                        marker_color=PALETTE[0], hovertemplate="%{x:,.1f} " + KT)
            fig.add_bar(y=[t.country(z) for z in top.index], x=top[f"d_gen_{s}"], orientation="h", name=t("sc_d_gen"),
                        marker_color=PALETTE[1], hovertemplate="%{x:,.1f} " + KT)
            fig.update_layout(barmode="group", bargap=0.25, hovermode="y unified",
                              title=dict(text=set_label(s), x=0, font=dict(size=14)))
            fig.update_yaxes(autorange="reversed")
            col.plotly_chart(fig_layout(fig, "", 520).update_xaxes(title=KT), width="stretch")
        show = eu.copy()
        show.index = [t.country(z) for z in show.index]
        ren = {"cons": t("col_cons_twh")}
        for s in SETS:
            sh = t("short_" + s)
            ren.update({f"int_b_{s}": f"{t('sc_int_today')} · {sh}", f"int_s_{s}": f"{t('sc_int_scen')} · {sh}",
                        f"d_int_{s}": f"{t('sc_d_int')} · {sh}", f"d_cons_{s}": f"{t('sc_d_attr')} · {sh}",
                        f"d_gen_{s}": f"{t('sc_d_gen')} · {sh}"})
        show = show.rename(columns=ren)
        show = show.reindex(show[ren["d_cons_lifecycle"]].abs().sort_values(ascending=False).index)
        show.index.name = t("col_country").split(" (")[0]
        st.dataframe(show.style.format("{:,.1f}"), width="stretch", height=360)
        st.caption(t("sc_europe_caption"))

    # --- monthly charts, winter months only
    h4(f"{t('sc_monthly')}")
    m_base = _monthly_full(dw)
    m_scen = _monthly_full(scen_all.loc[dw.index])
    fig = go.Figure()
    for s in SETS:
        fig.add_scatter(x=m_base.index, y=m_base[f"int_cons__{s}"], name=f"{t('sc_today')} · {t('short_' + s)}",
                        line=dict(color=PALETTE[0], width=2, dash=LINE_STYLE[s]), hovertemplate="%{y:.0f} " + GU)
        fig.add_scatter(x=m_scen.index, y=m_scen[f"int_cons__{s}"], name=f"{t('sc_scen')} · {t('short_' + s)}",
                        line=dict(color=PALETTE[2], width=2, dash=LINE_STYLE[s]), hovertemplate="%{y:.0f} " + GU)
    show_fig(fig_layout(fig, GU))
    st.caption(t("both_sets_note"))

    h4(f"{t('sc_energy_chart')}")
    loc_idx = dw.index.tz_convert("Europe/Zurich")
    mc = pd.Series(changes["H"].reindex(dw.index).to_numpy(), index=loc_idx)
    mI0 = pd.Series(dw["I"].to_numpy(), index=loc_idx)
    mI1 = pd.Series(scen_all.loc[dw.index, "I"].to_numpy(), index=loc_idx)
    full = mI0.resample("MS").count() > 96 * 7                 # skip partial months at the data edges
    mH = (mc.resample("MS").sum() / 4e6)[full]
    e0 = (mI0.resample("MS").sum() / 4e6)[full]
    e1 = (mI1.resample("MS").sum() / 4e6)[full]
    fig = go.Figure()
    fig.add_bar(x=mH.index, y=mH, name=t("sc_added_short"), marker_color=PALETTE[2], hovertemplate="%{y:.2f} TWh")
    fig.add_scatter(x=e0.index, y=e0, name=t("sc_imp_today"), line=dict(color=PALETTE[1], width=2),
                    hovertemplate="%{y:.2f} TWh")
    fig.add_scatter(x=e1.index, y=e1, name=t("sc_imp_scen"), line=dict(color=PALETTE[1], width=2, dash="dash"),
                    hovertemplate="%{y:.2f} TWh")
    show_fig(fig_layout(fig, "TWh"))
    st.caption(t("sc_caveat"))


# ---------------------------------------------------------------------------- emission factors
def _swiss_production_twh() -> pd.Series:
    """Swiss production per emission-factor mode in the selected period (TWh), to show which factors matter."""
    out = {}
    for c in config.CATEGORIES:
        col = f"prod__{c}"
        if col in raw:
            m = config.CAT_TO_MODE[c]
            out[m] = out.get(m, 0.0) + float(raw.loc[d.index, col].sum()) / 4e6
    return pd.Series(out)


def render_factors():
    st.markdown(t("factors_short"))
    link_to("tab_method", "link_factors", "ef_source_link")
    st.caption(t("fac_readonly"))
    wide = A.factors_wide(st.session_state.ef)
    num = {s_: st.column_config.NumberColumn(t(f"col_{s_}"), format="%.1f") for s_ in SETS}

    # --- 1. Switzerland: the value actually used for every technology, and where it comes from
    subheader(t("fac_h_ch"))
    st.caption(t("fac_ch_caption"))
    ch_rows = wide[wide.country == "CH"].set_index("mode")
    prod = _swiss_production_twh()
    rows = []
    for m in config.MODES:
        r = {"mode": t.mode(m)}
        cat = next(c for c in config.CATEGORIES if config.CAT_TO_MODE[c] == m)
        for s in SETS:
            if m in ch_rows.index and pd.notna(ch_rows.loc[m, s]):
                src = str(ch_rows.loc[m, "source"])
                r[s] = float(ch_rows.loc[m, s])
                r[f"o_{s}"] = t("fac_o_eu") if "EU value" in src else t("fac_o_ch")
            elif m in config.STORAGE_MODES:
                sv_ = storage_f[storage_f["set"] == s]["value"] if not storage_f.empty else pd.Series(dtype=float)
                r[s] = float(sv_.mean()) if len(sv_) else fac(s, "DEFAULT", cat)
                r[f"o_{s}"] = t("fac_o_storage")
            else:
                r[s] = fac(s, "DEFAULT", cat)
                r[f"o_{s}"] = t("fac_o_default")
        r["twh"] = prod.get(m, 0.0)
        rows.append(r)
    ch_tab = pd.DataFrame(rows)[["mode", "lifecycle", "o_lifecycle", "direct", "o_direct", "twh"]]
    st.dataframe(ch_tab, width="stretch", hide_index=True,
                 column_config={"mode": t("col_tech"), **num, "o_lifecycle": t("fac_origin"),
                                "o_direct": t("fac_origin"),
                                "twh": st.column_config.NumberColumn(t("col_prod_twh"), format="%.2f",
                                                                     help=period_label)})
    if not storage_f.empty:
        st.markdown(f"**{t('storage_endo')}**")
        sv = storage_f.pivot_table(index="year", columns="set", values="value")[[s for s in SETS]]
        sv.columns = [set_label(c) for c in sv.columns]
        sv.index.name = t("col_year")
        st.dataframe(sv.style.format("{:.0f}"), width="stretch")
        st.caption(t("storage_endo_caption"))

    # --- 2. Fallback values
    subheader(t("fac_h_default"))
    st.caption(t("fac_default_caption"))
    dflt = wide[wide.country == "DEFAULT"].copy()
    dflt["mode"] = dflt["mode"].map(t.mode)
    st.dataframe(dflt[["mode", "lifecycle", "direct", "source"]], width="stretch", hide_index=True,
                 column_config={"mode": t("col_tech"), **num, "source": t("col_source")})

    # --- 3. Every other country with its own values
    subheader(t("fac_h_other"))
    oth = wide[~wide.country.isin(["CH", "DEFAULT"])].copy()
    oth["mode"] = oth["mode"].map(t.mode)
    oth["country"] = oth["country"].map(lambda z: f"{t.country(z)} ({z})")
    st.dataframe(oth[["country", "mode", "lifecycle", "direct", "n", "years", "source"]], width="stretch",
                 hide_index=True, height=420,
                 column_config={"country": t("col_country"), "mode": t("col_tech"), **num,
                                "n": st.column_config.NumberColumn(t("col_n"), format="%d"),
                                "years": t("col_years"), "source": t("col_source")})


# ---------------------------------------------------------------------------- explanations and assumptions
def render_method():
    parts = t("method_text").strip().split("\n### ")          # [computed, two factor sets, factor source]
    parts = [p.split("\n", 1)[1] if "\n" in p else p for p in parts]
    header(t("src_h_ef"))
    st.markdown(parts[1])
    st.markdown(parts[2])
    header(t("src_h_method"))
    st.markdown(parts[0])
    st.markdown(t("method_math"))
    header(t("src_h_marg"))
    st.markdown(t("marginal_intro"))
    header(t("src_h_sc"))
    st.markdown(t("sc_intro"))
    st.markdown(t("sc_options_text"))
    header(t("src_h_assumptions"))
    st.markdown(t("limitations_text"))
    st.markdown("- " + t("sc_caveat"))
    link_to("tab_refs", "link_refs", "tab_refs")

    link_to("tab_repro", "link_repro", "repl_h")

    header(t("data_quality"))
    q = pd.DataFrame({
        t("q_ch_gen"): raw.loc[d.index, "q_ch_gen_missing"],
        t("q_ch_flow"): raw.loc[d.index, "q_ch_flow_filled"],
        t("q_deficit"): (raw.loc[d.index, "q_deficit"] > 1).astype(float),
    })
    q.index = q.index.tz_convert("Europe/Zurich")
    counts = q.groupby(q.index.year).size()
    qt = q.groupby(q.index.year).mean()[counts > 0.01 * counts.max()]   # drop slivers at the year edges
    unk = [c for c in raw if c.startswith("cons__") and c.endswith("__unknown")]
    u = raw.loc[d.index, unk].sum(axis=1) if unk else pd.Series(0.0, index=d.index)
    u.index = u.index.tz_convert("Europe/Zurich")
    dd = d["D"].copy()
    dd.index = u.index
    qt[t("q_unknown")] = (u.groupby(u.index.year).sum() / dd.groupby(dd.index.year).sum()).reindex(qt.index)
    zm = raw.loc[d.index, "q_zones_missing"].copy()
    zm.index = u.index
    qt[t("q_zones")] = zm.groupby(zm.index.year).mean().reindex(qt.index)
    qt.index.name = t("col_year")
    st.dataframe(qt.style.format("{:.1%}").format("{:.1f}", subset=[t("q_zones")]), width="stretch")
    for y in show_years:
        p = data_dir / "results" / f"notes_{y}.txt"
        if p.exists():
            st.caption(f"{y}: " + " · ".join(t.note(line) for line in p.read_text().splitlines()))


# ---------------------------------------------------------------------------- reproduction in R
def render_repro():
    subheader(t("repl_h"))
    left, right = st.columns([3, 2], gap="large")
    with left:
        from tracer.replication import default_month
        try:
            dy, dm = default_month(data_dir)
        except Exception:
            dy, dm = show_years[-1], 1
        months = [f"{y}-{m:02d}" for y in show_years for m in range(1, 13)]
        c1, c2 = st.columns([1, 3], vertical_alignment="bottom")
        pick = c1.selectbox(t("repl_month"), months, index=months.index(f"{dy}-{dm:02d}") if f"{dy}-{dm:02d}" in months else 0)
        st.markdown(t("repl_text", month=pick))
        if c2.button(t("repl_build"), icon=":material/package_2:"):
            import tempfile
            from tracer.replication import build
            with st.spinner(t("loading")):
                zp = build(data_dir, Path(tempfile.mkdtemp()) / f"co2_reproduction_{pick}.zip", int(pick[:4]), int(pick[5:]))
            st.session_state["repl_zip"] = (zp.name, zp.read_bytes())
        if "repl_zip" in st.session_state:
            nm, data_ = st.session_state["repl_zip"]
            st.download_button(t("repl_link"), data_, file_name=nm, mime="application/zip", type="primary")
        cols = t("repro_cols").split("|")
        st.dataframe(pd.DataFrame([[i + 1, *r.split("|")] for i, r in enumerate(t("repro_steps").split(";"))],
                                  columns=cols), hide_index=True, width="stretch")
    with right.container(border=True):
        st.caption(t("repro_how_h").upper())
        st.markdown(t("repro_how"))


# ---------------------------------------------------------------------------- references (APA 6th edition)
def render_refs():
    st.caption(t("refs_intro"))
    for key in ("data", "factors", "method", "policy", "software"):
        subheader(t(f"refs_h_{key}"))
        st.markdown("\n".join(f"- {r}" for r in sorted(REFS[key], key=str.lower)))


# ---------------------------------------------------------------------------- render the open tab only
RENDER = dict(zip(PAGES, [render_intro, render_overview, render_explorer, render_imports, render_origin,
                          render_patterns, render_marginal, render_scenario, render_factors, render_method, render_refs,
                          render_repro]))
if page in METHOD_PAGES:
    FIG["page"] = t("nav_methods")
    st.html(f'<h2 class="page">{t("nav_methods")}</h2>')
    with st.container(key="methsub"):           # small screens: the four parts of the method section as sub-tabs
        st.session_state["meth_sub"] = page
        st.pills(t("nav_methods"), METHOD_PAGES, key="meth_sub", label_visibility="collapsed",
                 format_func=lambda k: t(f"tab_{k}"), on_change=_from_pills, args=("meth_sub",))
elif page in HEAD:
    FIG["page"] = t(HEAD[page], years=years_label(show_years),
                    season=t("season_winter" if page == "scenario" else f"season_{season}"))
    st.html('<h2 class="page">' + t(HEAD[page], years=years_label(show_years),
            season=t("season_winter" if page == "scenario" else f"season_{season}")) + '</h2>')
RENDER[page]()
if st.query_params.get("tab") != page:
    st.query_params["tab"] = page

# Keep ?lang= in the address so that a shared link opens in the same language (done last, after the tabs).
if st.query_params.get("lang") != lang:
    st.query_params["lang"] = lang
