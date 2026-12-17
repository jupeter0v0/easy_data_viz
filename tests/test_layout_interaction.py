"""Browser regressions for real pointer input and resizing mounted dashboards."""

import pytest
import easy_data_viz as edv
from test_cockpit import sales
from test_streamlit_v1_link import _chromium


@pytest.fixture(scope="module")
def browser():
    with pytest.importorskip("playwright.sync_api").sync_playwright() as pw:
        chrome = pw.chromium.launch(executable_path=_chromium())
        yield chrome
        chrome.close()


@pytest.fixture
def page(browser):
    tab = browser.new_page(offline=True, reduced_motion="reduce", viewport={"width": 1320, "height": 960})
    errors = []
    tab.on("pageerror", lambda e: errors.append(str(e)))
    tab.set_default_timeout(3500)
    yield tab
    tab.close()
    assert not errors


def open_board(page, tmp_path, *cards, **opts):
    path = tmp_path / "board.html"
    edv.dashboard(*cards, link="scope", crossfilter=True, **opts).save(str(path))
    page.goto(path.as_uri())
    page.wait_for_selector('html[data-easy-ready="1"]')


def hit(page, index, coords):
    """Use the plotted coordinates. Let the chart library produce the click payload."""
    canvas = page.locator(f'[data-easy-chart="{index}"] canvas').first
    canvas.scroll_into_view_if_needed()
    x, y = page.evaluate("""([idx, point]) =>
        EasyViz.charts[idx].ec.convertToPixel({seriesIndex:0}, point)""", [index, coords])
    canvas.click(position={"x": x, "y": y})


def geometry(page):
    return page.evaluate("""() => {
        const errors = [];
        const cards = Array.from(document.querySelectorAll('.easy-card'));
        const boxes = cards.map(c=>c.getBoundingClientRect());
        if (document.documentElement.scrollWidth > innerWidth + 1) errors.push('page overflow');
        boxes.forEach((a,i) => {
          for (const b of boxes.slice(i+1)) {
            if (Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 &&
                Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1) errors.push('overlap '+i);
          }
          for (const c of cards[i].querySelectorAll('canvas,.easy-kpi-value,.easy-table-wrap')) {
            const r = c.getBoundingClientRect();
            if (r.left<a.left-1 || r.right>a.right+1 || r.top<a.top-1 || r.bottom>a.bottom+1)
              errors.push('outside '+i+' '+c.tagName);
          }
        });
        for (const c of EasyViz.charts) {
          if (c.ec && (Math.abs(c.ec.getWidth()-c.el.clientWidth)>1 ||
                        Math.abs(c.ec.getHeight()-c.el.clientHeight)>1 ||
                        c.el.clientWidth<160 || c.el.clientHeight<90))
            errors.push([c.index,c.el.clientWidth,c.el.clientHeight,c.ec.getWidth(),c.ec.getHeight()]);
        }
        return errors;
    }""")


@pytest.mark.parametrize("opts", [
    dict(cols=4, card_style="card"),
    dict(layout=[2, 2], direction="v", card_style="plain"),
    dict(layout=[2, 2], direction="h", theme="dark", card_style="glass"),
    dict(grid=(3, 2), layout=[[1, 2], [1, 1], [1, 1], [1, 2]], card_style="card"),
])
def test_resize_linked_layout(page, tmp_path, opts):
    df = sales()
    open_board(page, tmp_path,
               edv.kpi(df, value="收入", target="计划"),
               edv.bar(df, x="区", y="收入", drill=["区", "省", "市"]),
               edv.line(df, x="月", y="收入", color="渠道"),
               edv.table(df, link="scope", height=250), **opts)
    hit(page, 1, ["东", 30])
    assert page.locator(".easy-kpi-value").inner_text() == "60"
    errors = {}
    for w in (768, 690, 390, 320, 1440):
        page.set_viewport_size({"width": w, "height": 900})
        page.wait_for_function("""() => EasyViz.charts.every(c=>!c.ec ||
             (Math.abs(c.ec.getWidth()-c.el.clientWidth)<=1 &&
              Math.abs(c.ec.getHeight()-c.el.clientHeight)<=1))""", timeout=3200)
        issues = geometry(page)
        if issues:
            errors[w] = issues
        assert page.locator("tbody tr").count() == 3
    assert not errors
    page.locator('[data-easy-cell="渠道"][data-easy-val="线上"]').first.click()
    assert page.locator(".easy-kpi-value").inner_text() == "20"
    page.locator("[data-back]").click()
    assert page.locator(".easy-kpi-value").inner_text() == "60"
    page.locator("[data-easy-reset]").click()
    assert page.locator(".easy-kpi-value").inner_text() == "100"


def test_matrix_and_scatter_coordinates(page, tmp_path):
    df = sales()
    open_board(page, tmp_path, edv.heatmap(df, x="区", y="渠道", value="收入"),
               edv.scatter(df, x="收入", y="计划"), edv.kpi(df, value="收入"),
               edv.table(df, link="scope"))
    hit(page, 0, ["东", "线上"])
    assert page.locator(".easy-kpi-value").inner_text() == "20"
    assert page.locator("tbody tr").count() == 1
    hit(page, 0, ["东", "线上"])
    assert page.locator(".easy-kpi-value").inner_text() == "100"
    hit(page, 1, [30, 40])
    assert page.locator(".easy-kpi-value").inner_text() == "30"


def test_resize_sidebar_and_restore_legend(page, tmp_path):
    data = sales()
    open_board(page, tmp_path, edv.bar(data, x="区", y="收入"),
               edv.line(data, x="月", y="收入", color="渠道"),
               edv.pie(data, names="渠道", values="收入", donut=True),
               grid=(2, 2), layout=[[2, 1], [1, 1], [1, 1]], card_style="card")
    page.evaluate("""() => {
      EasyViz.charts[1].ec.dispatchAction({type:'legendToggleSelect', name:'线上'});
      document.querySelector('.easy-root').style.width='355px';
    }""")
    page.wait_for_function("""() => EasyViz.charts.every(c=>c.ec.getWidth() > 250 &&
        Math.abs(c.ec.getWidth()-c.el.clientWidth)<=1)""")
    assert not geometry(page)
    boxes = [card.bounding_box() for card in page.locator(".easy-card").all()]
    assert all(a["y"] + a["height"] <= b["y"] for a, b in zip(boxes, boxes[1:]))
    page.evaluate("document.querySelector('.easy-root').style.width='960px'")
    page.wait_for_function("EasyViz.charts[1].ec.getWidth() > 375")
    assert not geometry(page)
    assert page.evaluate("EasyViz.charts[1].state.legendSel['线上']") is False
    page.locator("[data-easy-reset]").click()
    assert page.evaluate("EasyViz.charts[1].state.legendSel") is None
    page.locator("[data-easy-theme]").click()
    page.evaluate("EasyViz.core.setPalette('tableau')")
    assert page.evaluate("EasyViz.charts.every(c => c.theme.name === 'dark')")
