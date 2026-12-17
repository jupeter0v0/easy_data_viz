"""场景示例的关键数据口径，同时检查 README 中的入口没有失效。"""

import importlib.util
from pathlib import Path

import pandas as pd
import pytest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
SALES_DEMO = EXAMPLES / "streamlit_sales_demo"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_kpi_example_aligns_prior_months_and_keeps_link(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(EXAMPLES))
    from _demo import two_year_sales

    frame = two_year_sales()
    months = frame.loc[frame["年度"] == "2025年", "月份"].unique()
    expected = frame.loc[(frame["年度"] == "2024年") & frame["月份"].isin(months), "销售额"].sum()
    assert len(months) < frame.loc[frame["年度"] == "2024年", "月份"].nunique()

    board = load(EXAMPLES / "kpi_cards.py").build(frame)
    current, baseline = board.charts[0].spec, board.charts[4].spec
    assert current["compare"]["static"]["base"] == pytest.approx(expected)
    assert current["link"] == baseline["link"] == "kpi"
    target = tmp_path / "kpi.html"
    board.save(str(target), inline=True)
    html = target.read_text(encoding="utf-8")
    assert "去年同期销售额" in html and "data-easy-metric" in html


def test_sales_view_shifts_exact_calendar_window():
    pytest.importorskip("streamlit")
    app = load(SALES_DEMO / "app.py")
    raw = pd.DataFrame({"下单日期": pd.to_datetime([
        "2025-01-15", "2025-01-16", "2025-02-01", "2025-02-02", "2026-01-16", "2026-02-01"
    ])})
    current, joined, (start, end), has_base = app.reporting_frames(raw, "2026-01-16", "2026-02-01")
    assert start.isoformat() == "2025-01-16"
    assert end.isoformat() == "2025-02-01"
    assert has_base and len(current) == 2
    assert joined.groupby("对比期").size().to_dict() == {"上年同期": 2, "本期": 2}

    _, current_only, _, has_base = app.reporting_frames(
        raw.loc[raw["下单日期"].dt.year == 2026], "2026-01-16", "2026-02-01"
    )
    assert not has_base
    assert set(current_only["对比期"]) == {"本期"}


def test_prep_caps_rows_and_keeps_order_counts_without_source_order_ids(tmp_path):
    prep = load(SALES_DEMO / "prepare_data.py")
    src = tmp_path / "erp.csv"
    pd.DataFrame({
        "SODATE": ["2026-01-02", "2026-01-02", "2026-01-05", "2026-02-01"],
        "PURCHASEORDER": ["A-001", "A-001", "A-002", "A-003"],
        "CUSTOMER": ["C1", "C1", "C2", "C2"],
        "MATERIAL": ["M1"] * 4,
        "SO_DEPTID": ["D1"] * 4,
        "SO_PSNDOC": ["P1"] * 4,
        "PK_TRADETYPE": ["T1"] * 4,
        "SRC_BILLTYPENAME": ["本地业务类别"] * 4,
        "MONEY_DE": [-400, 180, 600, 500],
        "NOTAX_DE1": [-300, 160, 550, 460],
        "QUANTITY_DE": [3, 1, 5, 2],
    }).to_csv(src, index=False)
    data = prep.build(str(src), 4, "2026-01-01", "2026-03-01")
    assert len(data) == 4 and data["订单号"].nunique() == 3
    assert data["订单号"].str.startswith("DEMO-").all()
    assert set(data["单据类型"]) == {"其他单据"}
    assert (data["销售额"] >= 0).all()
    assert len(prep.build(str(src), 2, "2026-01-01", "2026-03-01")) == 2
    with pytest.raises(ValueError, match="必须大于零"):
        prep.build(str(src), 0, "2026-01-01", "2026-03-01")
