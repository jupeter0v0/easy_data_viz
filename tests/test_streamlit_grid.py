"""Native st.grid placement, cross-mount linking and narrow-screen regression."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

from easy_data_viz.layout import parse_layout
from easy_data_viz.streamlit_grid import compact_rows, placements
from test_streamlit_v1_link import _port, _wait_for_server, _chromium

ROOT = Path(__file__).resolve().parents[1]


def test_explicit_placement():
    plan = parse_layout(3, [[2, 3, 1, 4], [1, 1, 2, 1], [1, 3, 1, 4]], grid=(2, 6))
    assert compact_rows(plan) is None
    assert list(placements(plan)) == [(1, 2, 1), (None, 1, 1), (2, 1, 4),
                                       (None, 1, 1), (0, 1, 4)]
    for bad in ([[0, 2, 1, 1]], [[1, 5, 1, 3]], [[1, 1, 1, 2], [1, 2, 2, 1]],
                [[1, 1, False, 1]]):
        with pytest.raises(ValueError):
            parse_layout(len(bad), bad, grid=(2, 6))


def test_compact_independent_rows():
    cells = [[1, 1, 1, 4], [1, 5, 1, 4], [1, 9, 1, 4], [2, 9, 1, 4], [2, 1, 1, 8]]
    assert compact_rows(parse_layout(5, cells, grid=(2, 12))) == [
        (3, [(0, 1), (1, 1), (2, 1)]), (3, [(4, 2), (3, 1)])
    ]
    assert compact_rows(parse_layout(1, [[1, 4, 1, 5]], grid=(1, 12))) is None


def test_native_grid(tmp_path):
    pytest.importorskip("streamlit", minversion="1.68")
    pw = pytest.importorskip("playwright.sync_api")
    chrome = _chromium()
    port = _port()
    log = tmp_path / "grid.log"
    url = "http://127.0.0.1:%s" % port
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT), os.getenv("PYTHONPATH", "")]))
    with log.open("w", encoding="utf8") as output:
        proc = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", "examples/streamlit_grid.py",
            "--server.headless=true", "--server.address=127.0.0.1", "--server.port=%s" % port,
            "--browser.gatherUsageStats=false",
        ], cwd=ROOT, env=env, stdout=output, stderr=subprocess.STDOUT)
        try:
            _wait_for_server(url, proc, log)
            with pw.sync_playwright() as driver:
                browser = driver.chromium.launch(executable_path=chrome)
                page = browser.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
                page.goto(url)
                pw.expect(page.locator('[data-testid="stGridCell"]')).to_have_count(5, timeout=25000)
                cards = page.locator(".easy-native .easy-card")
                pw.expect(cards).to_have_count(5, timeout=15000)
                page.wait_for_function("window.EasyViz && EasyViz.charts.length===5")
                boxes = [c.bounding_box() for c in cards.all()]
                assert boxes[2]["width"] > 1.8 * boxes[3]["width"]
                assert boxes[2]["y"] == boxes[3]["y"]
                val = page.locator(".easy-kpi-value").first
                pw.expect(val).to_have_text("130万")
                bar = cards.nth(2).locator("canvas").first
                xy = bar.evaluate("""node => EasyViz.charts.find(c=>c.el.contains(node))
                    .ec.convertToPixel({seriesIndex:0},['华东',200000])""")
                bar.click(position={"x": xy[0], "y": xy[1]})
                pw.expect(val).to_have_text("46.6万")
                page.locator('[data-easy-cell="渠道"][data-easy-val="直销"]').first.click()
                pw.expect(val).to_have_text("17.5万")
                pw.expect(page.locator(".easy-chip")).to_have_count(2)
                page.set_viewport_size({"width": 390, "height": 860})
                page.wait_for_function("""() => EasyViz.charts.every(c => 270 < c.el.clientWidth && c.el.clientWidth < 390)
                    && new Set(EasyViz.charts.map(c=>c.el.getBoundingClientRect().left)).size===1""")
                pw.expect(val).to_have_text("17.5万")
                page.locator("[data-easy-reset]").click()
                pw.expect(val).to_have_text("130万")
                pw.expect(page.locator(".easy-chip")).to_have_count(0)
                browser.close()
        finally:
            proc.terminate()
            proc.wait(timeout=15)
