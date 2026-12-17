"""Browser integration for same-page linking in Streamlit v1 iframes.

Optional dependencies: Streamlit, Playwright and a local Chromium/Chrome binary.
"""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

APP = """
import pandas as pd
import streamlit as st
import easy_data_viz as edv
from easy_data_viz import streamlit_v2

# Exercise the exact fallback used when components v2 isn't available.
streamlit_v2.is_available = lambda: False
st.set_page_config(layout="wide")
data = pd.DataFrame({
    "年份": [2025, 2025, 2026, 2026],
    "大区": ["华北", "华南", "华北", "华南"],
    "销量": [80, 100, 120, 70],
})
edv.bar(data, x="大区", y="销量", link=("sales", "out"), sort="x").show()
edv.kpi(data, value="销量", link=("sales", "in"), fmt="raw",
        compare={"年份": [2026, 2025]}).show()
edv.kpi(data, value="销量", link="other", fmt="raw",
        compare={"年份": [2026, 2025]}).show()
"""


def _chromium():
    override = os.environ.get("CHROME_PATH")
    if override:
        return override
    for name in ("chromium", "google-chrome", "chrome"):
        found = shutil.which(name)
        if found:
            try:
                result = subprocess.run([found, "--version"], capture_output=True, timeout=5)
                if result.returncode == 0:
                    return found
            except (OSError, subprocess.TimeoutExpired):
                continue
    pytest.skip("local Chromium/Chrome not installed; set CHROME_PATH")


def _port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_for_server(url, proc, log):
    expires = time.monotonic() + 40
    while time.monotonic() < expires and proc.poll() is None:
        try:
            with urlopen(url + "/_stcore/health", timeout=1) as resp:
                if resp.status == 200:
                    return
        except OSError:
            time.sleep(0.1)
    pytest.fail("Streamlit did not start:\n" + log.read_text(encoding="utf-8"))


def test_v1_link_recomputes_kpi_in_separate_show_calls(tmp_path):
    pytest.importorskip("streamlit")
    pw = pytest.importorskip("playwright.sync_api")
    chrome = _chromium()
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
             "--server.port", str(port),
             "--browser.gatherUsageStats", "false"],
            cwd=str(ROOT), env=env, stdout=output, stderr=subprocess.STDOUT,
        )
        try:
            _wait_for_server(url, proc, log)
            with pw.sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    executable_path=chrome, args=["--no-sandbox", "--disable-dev-shm-usage"])
                page = browser.new_page(viewport={"width": 1200, "height": 1000})
                page.goto(url)
                frames = page.locator("iframe")
                pw.expect(frames).to_have_count(3, timeout=30000)
                source = frames.nth(0).content_frame
                linked = frames.nth(1).content_frame
                isolated = frames.nth(2).content_frame
                value = ".easy-kpi-value"
                pw.expect(linked.locator(value)).to_have_text("190", timeout=30000)
                pw.expect(isolated.locator(value)).to_have_text("190", timeout=30000)
                # Resolve a pixel inside the bar from the live chart, then click
                # its actual canvas. No test-only state setter drives the UI.
                canvas = source.locator("canvas").first
                north = canvas.evaluate("""node => {
                  const chart = window.EasyViz.charts[0];
                  const city = chart.ec.convertToPixel({seriesIndex: 0}, ['华北', 100]);
                  const box = node.getBoundingClientRect();
                  const host = chart.el.getBoundingClientRect();
                  return {x: city[0] + host.left - box.left, y: city[1] + host.top - box.top};
                }""")
                canvas.click(position=north)
                pw.expect(linked.locator(value)).to_have_text("120")
                pw.expect(linked.locator(".easy-kpi-delta")).to_contain_text("50.0%")
                pw.expect(isolated.locator(value)).to_have_text("190")

                # The same rule is not relayed beyond a same-origin parent.
                frames.nth(1).evaluate("""frame => {
                  const duplicate = frame.cloneNode();
                  duplicate.setAttribute('sandbox', 'allow-scripts');
                  duplicate.id = 'opaque-v1';
                  document.body.appendChild(duplicate);
                }""")
                opaque = page.frame_locator("#opaque-v1")
                pw.expect(opaque.locator(value)).to_have_text("190", timeout=20000)

                # A new subscriber in the same parent inherits active filters.
                frames.nth(1).evaluate("""frame => {
                  const duplicate = frame.cloneNode();
                  duplicate.id = 'late-v1';
                  document.body.appendChild(duplicate);
                }""")
                late = page.frame_locator("#late-v1")
                pw.expect(late.locator(value)).to_have_text("120", timeout=20000)
                frames.nth(0).evaluate("frame => frame.remove()")
                pw.expect(late.locator(value)).to_have_text("190")
                browser.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


def test_standalone_html_does_not_install_frame_broker():
    import easy_data_viz as edv

    html = edv.bar(edv.sample_df(12), x="大区", y="销售额", link="sales").to_html()
    assert "__easyV1SiblingLinks" not in html
    assert '"linkAcrossFrames":true' not in html
