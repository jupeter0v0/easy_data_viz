"""Native links must agree across charts, KPI cards and tables."""
from typing import get_type_hints

import pandas as pd
import pytest

import easy_data_viz as edv
from test_streamlit_v1_link import _chromium


def sales():
    return pd.DataFrame({
        "区": ["东", "东", "东", "西"], "省": ["甲", "甲", "乙", "甲"],
        "市": ["城", "港", "城", "城"], "渠道": ["直营", "线上", "直营", "线上"],
        "月": ["1月", "1月", "2月", "2月"], "收入": [10, 20, 30, 40],
        "计划": [20, 30, 40, 50], "私有": ["不得嵌入"] * 4,
    })


def test_declarative_board():
    df = sales()
    board = edv.cockpit(df, "收入", by=["区", "省", "市"], time="月",
                        split="渠道", metrics=["计划"], detail=["市", "收入"])
    assert [c.spec["type"] for c in board.charts] == ["kpi", "kpi", "bar", "line", "pie", "table"]
    assert board.layout == [2, 3, 1]
    assert board.charts[0].spec["spark"]["y"] == "收入"
    assert board.charts[-1].spec["columns"] == ["市", "收入"]
    assert "区" in board.charts[-1].data["cols"]
    assert "不得嵌入" not in board.to_html()
    assert "私有" in df
    assert edv.cockpit(df, "收入", by="区", detail=False).layout == [1, 1]
    assert len(set(edv.__all__)) == len(edv.__all__)
    for func in (edv.sample_df, edv.bar, edv.geo_map):
        get_type_hints(func)
    chart = edv.bar(df, x="区", y="收入")
    board = edv.dashboard(chart, link="region", crossfilter=True)
    assert board.charts[0].spec["link"] == "region" and not chart.spec["link"]
    assert board.charts[0].data is chart.data


@pytest.mark.parametrize("kwargs", [{"by": []}, {"by": ["区", "区"]}, {"by": "无"},
                                    {"by": "区", "metrics": ["收入"]}, {"by": "省", "link": ""}])
def test_invalid(kwargs):
    with pytest.raises((ValueError, KeyError)):
        edv.cockpit(sales(), "收入", **kwargs)


def test_offline_crossfilter(tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    path = tmp_path / "cockpit.html"
    df = sales()
    board = edv.cockpit(df, "收入", by=["区", "省", "市"], split="渠道", target="计划")
    board.save(str(path))
    with pw.sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=_chromium())
        page = browser.new_page(offline=True, viewport={"width": 1280, "height": 900})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(path.as_uri())
        page.locator("canvas").first.wait_for()
        cards = page.locator(".easy-card")
        boxes = [card.bounding_box() for card in cards.all()]
        assert boxes[0]["y"] < boxes[1]["y"] == boxes[2]["y"] < boxes[3]["y"]
        assert boxes[0]["width"] > 2 * boxes[1]["width"]
        def click(index, name):
            page.evaluate("""([i, name]) => EasyViz.charts[i].ec.trigger(
                'click', {componentType:'series', name})""", [index, name])

        def check(value, rows):
            assert page.locator(".easy-kpi-value").inner_text().strip() == str(value)
            assert page.locator("tbody tr").count() == rows

        check(100, 4)
        click(1, "东")
        click(1, "甲")
        check(30, 2)
        click(2, "线上")
        check(20, 1)
        title = page.evaluate("EasyViz.charts[2].ec.getOption().title[0]")
        assert title["text"] == "20" and title["subtext"] == "线上"
        assert "30" in page.locator(".easy-kpi-badge").inner_text()
        assert page.locator(".easy-chip").count() == 2
        page.get_by_role("button", name="清除渠道筛选").click()
        check(30, 2)
        title = page.evaluate("EasyViz.charts[2].ec.getOption().title[0]")
        assert title["text"] == "30" and title["subtext"] == "合计"
        page.locator('[data-easy-cell="渠道"][data-easy-val="直营"]').first.click()
        assert page.locator(".easy-kpi-value").inner_text() == "10"
        assert page.evaluate("EasyViz.charts[2].state.filters") == {"区": "东", "省": "甲", "渠道": "直营"}
        page.locator("[data-back]").click()
        assert page.locator(".easy-kpi-value").inner_text() == "40"
        page.locator("[data-easy-reset]").click()
        check(100, 4)
        page.set_viewport_size({"width": 390, "height": 800})
        page.wait_for_function("document.body.scrollWidth <= 390")
        boxes = [card.bounding_box() for card in cards.all()]
        assert all(a["y"] + a["height"] <= b["y"] for a, b in zip(boxes, boxes[1:]))
        edv.dashboard(edv.progress(df, x="区", y="收入"), edv.tile(df, names="渠道", values="收入"),
                      edv.kpi(df, value="收入"), edv.table(df, link=("g", "in")),
                      link="g", crossfilter=True).save(str(path))
        page.reload()
        page.locator(".easy-progress-row[data-easy-val=东]").press("Enter")
        page.locator(".easy-tile[data-easy-val=直营]").click()
        check(40, 2)
        assert page.locator("td[data-easy-cell]").count() == 0
        assert not errors
        browser.close()


def test_linked_table_uses_chart_population():
    data = edv.sample_df(rows=1200)
    assert edv.table(data).data["n"] == 200
    assert edv.table(data, link="g").data["n"] == len(data)
    assert edv.table(data, link="g", max_rows=80).data["n"] == 80
    assert edv.cockpit(data, "销售额", by="大区").charts[-1].data["n"] == len(data)
    with pytest.raises(ValueError, match="采样"):
        edv.dashboard(edv.table(data), link="g")


def test_core_boundary_and_theme():
    assert all(not hasattr(edv, name) for name in ("suggest", "init_llm", "cached", "describe_dataframe"))
    assert edv.palette.DEFAULT_PALETTE == "coast"
    chart = edv.bar(sales(), x="区", y="收入")
    page = edv.dashboard(chart, theme="dark").to_html()
    assert '"theme": "dark"' in page
    assert chart.spec["theme"] == "light"


def test_channel_colors_and_current_targets(tmp_path):
    """Series and slices keep their hue when a filter changes channel rank."""
    pw = pytest.importorskip("playwright.sync_api")
    df = sales()
    history = pd.concat([df.assign(年=2024), df.assign(年=2023)])
    path = tmp_path / "colors.html"
    edv.dashboard(
        edv.bar(df, x="区", y="收入"),
        edv.line(df, x="月", y="收入", color="渠道"),
        edv.pie(df, names="渠道", values="收入", donut=True),
        edv.kpi(history, value="收入", target="计划", compare={"年": [2024, 2023]}),
        link="scope", crossfilter=True, theme="dark",
    ).save(str(path))
    with pw.sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=_chromium())
        page = browser.new_page(offline=True)
        page.goto(path.as_uri())
        page.locator("canvas").first.wait_for()

        def colors():
            return page.evaluate("""() => {
              const line = EasyViz.charts[1].ec.getOption();
              const ring = EasyViz.charts[2].ec.getOption().series[0].data;
              return [line.series.find(s => s.name === '线上').color,
                      ring.find(s => s.name === '线上').itemStyle.color];
            }""")

        pair = colors()
        assert pair[0] and pair[0] == pair[1]
        assert "140" in page.locator(".easy-kpi-badge").inner_text()
        page.evaluate("EasyViz.charts[0].ec.trigger('click', {componentType:'series', name:'西'})")
        assert colors() == pair
        assert "50" in page.locator(".easy-kpi-badge").inner_text()
        browser.close()
