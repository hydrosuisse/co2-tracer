"""Chart download for the local app: PNG, SVG or PDF, always 16:9, with title and source line.

Rendering uses kaleido (pip install kaleido), which needs Chrome or Chromium; if Chrome is missing,
`plotly_get_chrome` installs one. The Computer Modern fonts are loaded into the rendering page from static/fonts,
so the exported charts use the same type as the app.
"""
from __future__ import annotations

import base64
import copy
import json
import re
import tempfile
from functools import lru_cache
from pathlib import Path

import plotly.graph_objects as go

W, H, SCALE = 1600, 900, 1.55          # 16:9; fonts and margins are scaled up from the on-screen chart
FONTS = Path(__file__).resolve().parent.parent / "static" / "fonts"
NAVY, MUTED = "#00335D", "#5f7488"


class ExportUnavailable(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _font_script() -> Path:
    """Script for kaleido's rendering page (kaleido accepts extra scripts only). Chrome turns the chart SVG into an
    image, and an image cannot use the page's fonts; so Plotly.toImage is wrapped: it builds the SVG, puts the fonts
    into it (@font-face with the font data inline) and only then makes the PNG."""
    rules = []
    for f, w in (("cmu-serif-500-roman", 400), ("cmu-serif-700-roman", 700)):
        p = FONTS / f"{f}.woff2"
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode()
            rules.append(f"@font-face{{font-family:'CMU Serif';font-weight:{w};"
                         f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}")
    js = r"""(function(){
var CSS = %s;
// the page also gets the fonts (binary data: ready at once), so Plotly measures labels with the right widths
CSS.replace(/font-weight:(\d+);src:url\(data:font\/woff2;base64,([^)]+)\)/g, function(_, w, b64){
  var s = atob(b64), a = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
  document.fonts.add(new FontFace('CMU Serif', a.buffer, {weight: w}));
});
var orig = Plotly.toImage;
function withFonts(svg){ return svg.replace(/(<svg[^>]*>)/, '$1<defs><style>' + CSS + '</style></defs>'); }
Plotly.toImage = function(gd, o){
  var fmt = o.format, opts = Object.assign({}, o, {format: 'svg', imageDataOnly: true});
  if (fmt !== 'svg' && fmt !== 'png' && fmt !== 'jpeg' && fmt !== 'webp') return orig(gd, o);
  return orig(gd, opts).then(function(svg){
    svg = withFonts(svg);
    if (fmt === 'svg') return o.imageDataOnly ? svg : 'data:image/svg+xml,' + encodeURIComponent(svg);
    return new Promise(function(ok, fail){
      var w = Math.round(o.width * (o.scale || 1)), h = Math.round(o.height * (o.scale || 1));
      var img = new Image(); img.onerror = fail;
      img.onload = function(){ var c = document.createElement('canvas'); c.width = w; c.height = h;
        var g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.drawImage(img, 0, 0, w, h);
        var url = c.toDataURL('image/' + fmt); ok(o.imageDataOnly ? url.slice(url.indexOf(',') + 1) : url); };
      img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    });
  });
};
})();""" % json.dumps("".join(rules))
    p = Path(tempfile.gettempdir()) / "co2_tracer_fonts.js"
    p.write_text(js, encoding="utf-8")
    return p


def build(fig: go.Figure, title: str, subtitle: str, source_html: str) -> go.Figure:
    """Copy of the on-screen figure, laid out for a 16:9 page with title and source line."""
    f = go.Figure(copy.deepcopy(fig.to_dict()))
    lay = f.layout
    m = lay.margin
    size = round(((lay.font.size or 13) if lay.font else 13) * SCALE)
    head = title + (f"<br><span style='font-size:{round(16 * SCALE)}px;color:{MUTED}'>{subtitle}</span>"
                    if subtitle and subtitle != title else "")
    f.update_layout(width=W, height=H, autosize=False,
                    font=dict(size=size, family="CMU Serif, Georgia, serif"),
                    title=dict(text=head, x=0.012, xanchor="left", y=0.975, yanchor="top",
                               font=dict(size=round(19 * SCALE), color=NAVY)),
                    margin=dict(l=max(80, (m.l or 0) * SCALE), r=max(30, (m.r or 0) * SCALE),
                                t=125 if subtitle else 95, b=max(40, (m.b or 0) * SCALE) + 70))
    # a horizontal legend below the plot would run into the source line: move it to the right
    if f.layout.showlegend is not False and (lay.legend.orientation or "v") == "h":
        f.update_layout(legend=dict(orientation="v", x=1.01, xanchor="left", y=1, yanchor="top"))
        names = [re.sub(r"<[^>]+>", "", tr.name or "") for tr in f.data if tr.showlegend is not False]
        longest = max((len(n) for n in names), default=0)
        f.update_layout(margin_r=min(0.4 * W, max(f.layout.margin.r, 60 + 0.5 * size * longest)))
    if any(getattr(getattr(tr, "marker", None), "showscale", False) or getattr(tr, "showscale", False) for tr in f.data):
        f.update_layout(margin_r=max(f.layout.margin.r, 160))        # room for the colour bar and its title
    f.add_annotation(xref="paper", yref="paper", x=0, xanchor="left", y=0, yanchor="bottom",
                     yshift=-(f.layout.margin.b - 14), showarrow=False, align="left", text=source_html,
                     font=dict(size=round(10.5 * SCALE), color=MUTED))
    return f


def render(fig: go.Figure, fmt: str, title: str, subtitle: str, source_html: str) -> bytes:
    try:
        import kaleido
    except ImportError as e:
        raise ExportUnavailable("pip install kaleido") from e
    f = build(fig, title, subtitle, source_html)
    try:
        pg = kaleido.PageGenerator(others=[_font_script()], mathjax=False)
        topo = FONTS.parent / "topojson"            # map outlines for geo charts, bundled with the app
        return kaleido.calc_fig_sync(f, opts=dict(format=fmt, width=W, height=H, scale=1.5 if fmt == "png" else 1),
                                     topojson=topo.as_uri() + "/" if topo.exists() else None,
                                     kopts=dict(page_generator=pg))
    except Exception as e:                                  # Chrome missing or failing
        raise ExportUnavailable(str(e)) from e


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9äöüéèà]+", "-", text.replace("₂", "2").lower()).strip("-")
    return s[:60] or "chart"
