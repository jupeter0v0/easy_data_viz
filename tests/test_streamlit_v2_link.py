"""Live Chromium regression: same-page components communicate by link group."""
import os
import subprocess
import sys

import pytest

from test_streamlit_v1_link import ROOT, _chromium, _port, _wait_for_server

APP = """
import pandas as pd
import streamlit as st
import easy_data_viz as edv

st.set_page_config(layout="wide")
data = pd.DataFrame({
    "年份": [2025, 2025, 2026, 2026],
    "大区": ["华北", "华南", "华北", "华南"],
    "销量": [80, 100, 120, 70],
})
def bar(group):
    return edv.bar(data, x="大区", y="销量", link=group, sort="x")
def kpi(group):
    return edv.kpi(data, value="销量", link=(group, "in"), fmt="raw",
                   compare={"年份": [2026, 2025]})

a, b, c = st.columns(3)
with a:
    bar("sales").show()
with b:
    kpi("sales").show()
with c:
    kpi("other").show()

result = edv.streamlit_dashboard(bar("sales"), key="duplicate", on_select=lambda: None)
st.write("Received " + str(result.select.get("value")) if result.select else "No click")
edv.streamlit_dashboard(bar("other"), key="other_bar")
"""


def test_v2_link_when_components_have_separate_mounts(tmp_path):
    pytest.importorskip("streamlit")
    pw = pytest.importorskip("playwright.sync_api")
    import easy_data_viz as edv

    if not edv.streamlit_available():
        pytest.skip("Streamlit components v2 unavailable")
    app = tmp_path / "app.py"
    app.write_text(APP, encoding="utf-8")
    port = _port()
    url = "http://127.0.0.1:%s" % port
    log = tmp_path / "streamlit.log"
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(
        [str(ROOT), os.environ.get("PYTHONPATH", "")]).rstrip(os.pathsep))
    with log.open("w", encoding="utf-8") as output:
        proc = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", str(app),
             "--server.headless", "true", "--server.address", "127.0.0.1",
             "--server.port", str(port), "--browser.gatherUsageStats", "false"],
            cwd=str(ROOT), env=env, stdout=output, stderr=subprocess.STDOUT,
        )
        try:
            _wait_for_server(url, proc, log)
            with pw.sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    executable_path=_chromium(), args=["--no-sandbox", "--disable-dev-shm-usage"])
                page = browser.new_page(viewport={"width": 1350, "height": 1100})
                page.goto(url)
                hosts = page.locator("[data-easy-ready='1']:not(html)")
                pw.expect(hosts).to_have_count(5, timeout=30000)
                values = page.locator(".easy-kpi-value")
                pw.expect(values).to_have_text(["190", "190"])
                page.wait_for_function("""() => {
                  const bars = EasyViz.charts.filter(c => c.spec.type === 'bar' && c.spec.link === 'sales');
                  return bars.length === 2 && bars[0].spec.id === bars[1].spec.id &&
                         bars[0].spec._linkSourceId !== bars[1].spec._linkSourceId;
                }""")

                def click_bar(n, category, y):
                    canvas = hosts.nth(n).locator("canvas").first
                    canvas.scroll_into_view_if_needed()
                    position = canvas.evaluate("""(node, p) => {
                      const chart = window.EasyViz.charts.find(c => c.el.contains(node));
                      const pixel = chart.ec.convertToPixel({seriesIndex: 0}, p);
                      const box = node.getBoundingClientRect();
                      const host = chart.el.getBoundingClientRect();
                      return {x: pixel[0] + host.left - box.left, y: pixel[1] + host.top - box.top};
                    }""", [category, y])
                    canvas.click(position=position)

                click_bar(0, "华北", 100)
                pw.expect(values).to_have_text(["120", "190"])
                pw.expect(page.locator(".easy-kpi-delta").first).to_contain_text("50.0%")
                pw.expect(page.get_by_text("No click")).to_be_visible()
                assert page.evaluate("""() => EasyViz.charts.filter(c => c.spec.type === 'bar' &&
                    c.spec.link === 'sales').map(c => Object.keys(c.state.filters).length).sort()""") == [0, 1]

                click_bar(4, "华南", 90)
                pw.expect(values).to_have_text(["120", "70"])
                pw.expect(hosts.nth(1).locator("[data-clear-link='other']")).to_have_count(0)
                hosts.nth(1).locator("[data-clear-link='sales']").click()
                pw.expect(values).to_have_text(["190", "70"])

                # The physical clicks above cover canvas hit testing.
                # Dispatch the chart event for the callback regression to
                # avoid racing ECharts animation immediately after reset.
                hosts.nth(3).locator("canvas").first.evaluate("""node => {
                  const chart = EasyViz.charts.find(c => c.el.contains(node));
                  chart.ec.trigger('click', {
                    componentType: 'series', name: '华南', seriesIndex: 0, value: 170
                  });
                }""")
                pw.expect(page.get_by_text("Received 华南")).to_be_visible()
                pw.expect(values).to_have_text(["70", "70"])
                browser.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
