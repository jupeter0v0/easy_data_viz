# -*- coding: utf-8 -*-
"""Streamlit 示例：用一句中文描述，让大模型自动选对比图并给出源码。

    pip install "eazy_data_viz[streamlit]"
    export DEEPSEEK_API_KEY="sk-..."      # 或者在页面里填
    streamlit run examples/streamlit_suggest.py

页面里做了什么：

1. 选择示例数据或上传 CSV / Excel / JSON；
2. 输入「想分析什么」，例如“对比各大区、各渠道的销售额”；
3. 调用 ``edv.suggest``：datadesc 生成数据说明 → DeepSeek 选图 → 自动校验/补全 → 出图；
4. 图表下方直接给出等价源码，点右上角复制即可粘回自己的脚本。
"""
from __future__ import annotations

import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

import eazy_data_viz as edv  # noqa: E402


st.set_page_config(page_title="AI 选图助手 · eazy_data_viz", layout="wide")
st.title("AI 选图助手")
st.caption(
    "输入数据和一句分析方向，大模型会从 eazy_data_viz 的全部对比图中挑最合适的，"
    "支持 KPI 卡片、下钻、联动和多图看板；生成后在下面附上可直接复制的 Python 源码。"
)


@st.cache_data(show_spinner=False)
def load_sample(rows: int) -> pd.DataFrame:
    return edv.sample_df(rows=rows)


@st.cache_data(show_spinner=False)
def describe(df: pd.DataFrame) -> str:
    return edv.describe_dataframe(df)


def read_upload(uploaded) -> pd.DataFrame:
    name = (uploaded.name or "").lower()
    raw = uploaded.getvalue()
    if name.endswith((".xlsx", ".xls")):
        try:
            return pd.read_excel(io.BytesIO(raw))
        except ImportError as exc:  # pragma: no cover - 取决于环境
            raise RuntimeError("读取 Excel 需要 openpyxl：pip install openpyxl") from exc
    if name.endswith(".json"):
        obj = json.loads(raw.decode("utf-8"))
        return obj if isinstance(obj, pd.DataFrame) else pd.DataFrame(obj)
    for enc in ("utf-8", "utf-8-sig", "gbk"):
        try:
            return pd.read_csv(io.BytesIO(raw), encoding=enc)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(io.BytesIO(raw), encoding="utf-8", errors="replace")


def signature(df: pd.DataFrame, aspect: str, model: str, base_url: str) -> tuple:
    try:
        import pandas as _pd

        digest = int(
            _pd.util.hash_pandas_object(df.head(2000), index=False).sum()
        )
    except Exception:
        digest = 0
    return (df.shape, tuple(map(str, df.columns)), digest, aspect, model, base_url)


# ---------------------------------------------------------------------------
# 侧栏：数据与模型
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("① 数据")
    source = st.radio("数据来源", ["示例数据", "上传文件"], horizontal=True)
    df = None
    if source == "示例数据":
        rows = st.slider("示例数据行数", 300, 5000, 1200, step=100)
        df = load_sample(rows)
        st.caption("示例数据覆盖日期、大区、省份、产品、渠道、销售额、利润等字段，适合演示。")
    else:
        uploaded = st.file_uploader("上传 CSV / Excel / JSON", type=["csv", "xlsx", "xls", "json"])
        if uploaded is not None:
            try:
                df = read_upload(uploaded)
                st.success("已读取 %d 行 × %d 列" % df.shape)
            except Exception as exc:
                st.error("读取失败：%s" % exc)

    st.header("② 大模型")
    default_key = os.environ.get("DEEPSEEK_API_KEY", "")
    api_key = st.text_input(
        "API Token",
        value=default_key,
        type="password",
        help="默认使用 DeepSeek。也可用环境变量 DEEPSEEK_API_KEY，避免每次粘贴。",
    )
    with st.expander("高级：模型与服务地址", expanded=False):
        model = st.text_input("模型", value=edv.llm_config().model)
        base_url = st.text_input("Base URL", value=edv.llm_config().base_url)
        st.caption("任何 OpenAI 兼容的 /chat/completions 服务都可以填在这里。")

if df is None:
    st.info("请选择示例数据，或上传一个文件。")
    st.stop()

# ---------------------------------------------------------------------------
# 主区：分析方向 + 生成
# ---------------------------------------------------------------------------
left, right = st.columns([1, 2], gap="large")

with left:
    st.subheader("想分析什么")
    examples = [
        "对比各大区、各渠道的销售额，找出贡献最大的类目",
        "对比各产品在全年各月的销售额走势",
        "对比销售额和利润，看看哪些大区更赚钱",
        "对比各渠道的订单数和客单价",
        "看看各产品销售额的帕累托分布",
        "做一个销售总览看板：KPI 总销售额 + 各月趋势 + 各大区对比，三张图联动",
        "华东大区按省份、城市逐级下钻看销售额",
        "用漏斗看各渠道的销售额贡献",
    ]
    picked = st.selectbox("常用方向（可选）", ["自定义"] + examples, index=1)
    aspect = st.text_area(
        "分析方向",
        value=examples[0] if picked == "自定义" else picked,
        height=110,
        placeholder="例如：对比华东和华南各渠道的销售额",
    )
    st.caption("越具体越好：说清“对比谁、看什么指标、按什么维度”。")
    generate = st.button("生成对比图", type="primary", width="stretch")

    with st.expander("查看数据说明（发给大模型的内容）", expanded=False):
        st.markdown(describe(df))

with right:
    st.subheader("数据集预览")
    st.dataframe(df.head(20), width="stretch", height=300)
    st.caption("共 %d 行 × %d 列" % df.shape)
    result = st.session_state.get("suggest_result")
    stored_key = st.session_state.get("suggest_key")
    if result is not None and stored_key != signature(df, aspect, model, base_url):
        result = None
        st.caption("数据或分析方向已变化，请点击左侧「生成对比图」重新生成。")

if generate:
    if not aspect.strip():
        st.error("请先写一句想分析的方向。")
    elif not api_key.strip():
        st.error("请填写 API Token（或在环境变量里设置 DEEPSEEK_API_KEY）。")
    else:
        with st.spinner("正在生成数据说明 → 请大模型选图 → 出图…"):
            try:
                edv.init_llm(api_key, model=model, base_url=base_url)
                result = edv.suggest(
                    df,
                    aspect,
                    api_key=api_key,
                    model=model,
                    base_url=base_url,
                    show=False,  # 下面统一渲染，保证源码在图之后
                )
                st.session_state["suggest_result"] = result
                st.session_state["suggest_key"] = signature(df, aspect, model, base_url)
            except Exception as exc:
                result = None
                st.error("生成失败：%s" % exc)

if result is not None:
    with right:
        st.divider()
        st.subheader("生成结果")
        if len(result.charts) > 1:
            st.caption(
                "共 %d 张图；同组图表共用 link，点击任意一张会联动筛选其它图。"
                % len(result.charts)
            )
        else:
            st.caption("图表类型：%s" % result.chart_type)
        result.show()
        st.download_button(
            "下载这段源码",
            data=result.code,
            file_name="suggest_dashboard.py" if len(result.charts) > 1 else "suggest_chart.py",
            mime="text/x-python",
        )
elif not generate:
    with right:
        st.info("在左侧输入分析方向，点击「生成对比图」。")
