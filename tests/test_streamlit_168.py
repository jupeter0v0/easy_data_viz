# -*- coding: utf-8 -*-
"""Streamlit 1.68 兼容性冒烟测试（pytest 风格）。

覆盖：
* components v2 路径：``Chart.show()`` / ``streamlit_dashboard`` 不抛异常、无弃用警告；
* suggest 示例页：点击生成后能显示图表 + 源码。
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

pytest.importorskip("streamlit")

from streamlit.testing.v1 import AppTest  # noqa: E402

import eazy_data_viz as edv  # noqa: E402

S = sys.modules["eazy_data_viz.suggest"]


def _write_app(code: str) -> str:
    fd, path = tempfile.mkstemp(prefix="edv_app_", suffix=".py")
    os.close(fd)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(code)
    return path


def test_v2_component_path_smoke():
    app = _write_app(
        """
import sys
sys.path.insert(0, %r)
import streamlit as st
import eazy_data_viz as edv

df = edv.sample_df(rows=80)
edv.bar(df, x="大区", y="销售额").show()
result = edv.streamlit_dashboard(
    [edv.line(df, x="月份", y="销售额", color="渠道")], cols=1, title="t"
)
st.write("select", getattr(result, "select", None))
"""
        % ROOT
    )
    try:
        at = AppTest.from_file(app, default_timeout=90)
        at.run()
        assert not at.exception, [e.message for e in at.exception]
        assert not at.warning, [w.value for w in at.warning]
    finally:
        os.remove(app)


def test_suggest_demo_shows_chart_and_code():
    plan = {
        "chart": "bar",
        "params": {"x": "大区", "y": "销售额", "color": "渠道", "agg": "sum"},
        "title": "各大区销售额",
        "reason": "对比类目",
    }
    original = S._chat_completion

    def fake(*args, **kwargs):
        return json.dumps(plan, ensure_ascii=False)

    S._chat_completion = fake
    try:
        at = AppTest.from_file(
            os.path.join(ROOT, "examples", "streamlit_suggest.py"),
            default_timeout=120,
        )
        at.run()
        at.text_input[0].input("sk-test")
        at.button[0].click().run()
        assert not at.exception, [e.message for e in at.exception]
        assert not at.error, [e.value for e in at.error]
        assert at.code, "没有渲染源码"
        assert "edv.bar(" in at.code[0].value
        assert 'x="大区"' in at.code[0].value
    finally:
        S._chat_completion = original


def test_suggest_demo_multi_dashboard_with_kpi_drill_link():
    """多图看板：KPI + 趋势 + 下钻柱状图，同一 link 联动。"""
    plan = {
        "title": "销售总览",
        "desc": "KPI、趋势与下钻联动",
        "cols": 2,
        "reason": "先总览再拆解",
        "charts": [
            {"chart": "kpi", "params": {"value": "销售额", "agg": "sum", "label": "总销售额", "link": "g1"}},
            {"chart": "line", "params": {"x": "日期", "y": "销售额", "agg": "sum", "link": "g1"}},
            {"chart": "bar", "params": {"x": "大区", "y": "销售额", "drill": ["大区", "省份"], "link": "g1"}},
        ],
    }
    original = S._chat_completion

    def fake(*args, **kwargs):
        return json.dumps(plan, ensure_ascii=False)

    S._chat_completion = fake
    try:
        at = AppTest.from_file(
            os.path.join(ROOT, "examples", "streamlit_suggest.py"),
            default_timeout=120,
        )
        at.run()
        at.text_input[0].input("sk-test")
        at.button[0].click().run()
        assert not at.exception, [e.message for e in at.exception]
        assert not at.error, [e.value for e in at.error]
        assert at.code, "没有渲染源码"
        code = at.code[0].value
        assert "edv.kpi(" in code and "edv.show(" in code
        assert 'drill=["大区", "省份"]' in code
        assert 'link="g1"' in code
    finally:
        S._chat_completion = original
