# -*- coding: utf-8 -*-
"""Streamlit 1.68 兼容性冒烟测试（pytest 风格）。

覆盖：
* components v2 路径：``Chart.show()`` / ``streamlit_dashboard`` 不抛异常、无弃用警告；
"""
from __future__ import annotations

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
import easy_data_viz as edv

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
