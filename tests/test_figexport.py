import importlib.util

import plotly.graph_objects as go
import pytest

from tracer import figexport as F


def _fig():
    f = go.Figure([go.Scatter(y=[1, 3, 2], name="Verbrauch · Lebenszyklus"), go.Scatter(y=[2, 1, 3], name="B")])
    f.update_layout(height=380, margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=-0.12))
    return f


def test_export_layout_is_16_9_with_title_and_source():
    f = F.build(_fig(), "Monatliche CO₂-Intensität", "Verbrauchsmix Schweiz", 'Quelle: <a href="https://x">x</a>')
    assert (f.layout.width, f.layout.height) == (1600, 900)
    assert "Monatliche" in f.layout.title.text and "Verbrauchsmix" in f.layout.title.text
    assert any("Quelle" in a.text for a in f.layout.annotations)
    assert f.layout.legend.orientation == "v"          # moved to the right, clear of the source line


@pytest.mark.skipif(importlib.util.find_spec("kaleido") is None, reason="kaleido not installed")
def test_render_png_svg_pdf():
    try:
        png = F.render(_fig(), "png", "T", "S", "Quelle")
    except F.ExportUnavailable as e:
        pytest.skip(f"no Chrome for kaleido: {e}")
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    svg = F.render(_fig(), "svg", "T", "S", "Quelle")
    assert b"<svg" in svg[:400] and b"CMU Serif" in svg
    assert F.render(_fig(), "pdf", "T", "S", "Quelle")[:5] == b"%PDF-"
