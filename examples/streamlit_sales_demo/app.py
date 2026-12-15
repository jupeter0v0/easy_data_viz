"""完整销售驾驶舱：同期对照、浏览器联动和可核对的明细。"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import eazy_data_viz as edv

DATA = Path(os.environ.get("EDV_SALES_CSV", HERE / "data" / "sales_demo.csv"))
GROUP = "sales"
REQUIRED = {
    "订单号", "下单日期", "大区", "省份", "客户", "客户简称", "产品大类", "产品线",
    "订单类型", "数量", "销售额", "已回款", "应收余额",
}


@st.cache_data(show_spinner="正在加载销售样例…")
def load_data(path: Path, version: int) -> pd.DataFrame:
    # version 用于文件被替换后的缓存失效。
    df = pd.read_csv(path, dtype={"订单号": "string"})
    missing = REQUIRED.difference(df.columns)
    if missing:
        raise ValueError(f"CSV 缺少列：{'、'.join(sorted(missing))}")
    df["下单日期"] = pd.to_datetime(df["下单日期"], errors="raise").dt.normalize()
    if df.empty or df["下单日期"].isna().any():
        raise ValueError("CSV 必须含有效的下单日期。")
    for col in ("销售额", "已回款", "应收余额", "数量"):
        df[col] = pd.to_numeric(df[col], errors="raise")
    return df


def reporting_frames(df, start, end):
    """以日历区间对齐去年同期；不把缺失基期伪装成 0%。"""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    dates = df["下单日期"]
    base_start = start - pd.DateOffset(years=1)
    base_end = end - pd.DateOffset(years=1)
    current = df.loc[dates.between(start, end)].assign(对比期="本期")
    baseline = df.loc[dates.between(base_start, base_end)].assign(对比期="上年同期")
    joined = pd.concat([current, baseline], ignore_index=True)
    return current, joined, (base_start.date(), base_end.date()), not baseline.empty


def kpis(data, has_base):
    compare = {"对比期": ["本期", "上年同期"]} if has_base else None
    options = dict(compare=compare, link=GROUP)
    return [
        edv.kpi(data, value="销售额", label="本期销售额", fmt="compact",
                hint="明细行含税金额之和", **options),
        edv.kpi(data, value="订单号", agg="unique", label="本期订单数",
                hint="按订单号去重", accent=1, **options),
        edv.kpi(data, value="客户", agg="unique", label="本期客户数",
                hint="按客户名称去重", accent=2, **options),
        edv.kpi(data, metrics={"回款": "已回款", "收入": "销售额"}, expr="回款 / 收入 * 100",
                label="本期回款率", fmt="percent", accent=3,
                hint="总回款 ÷ 总销售额；同比显示相对增幅", **options),
    ]


def charts_for(current):
    current = current.assign(月份=current["下单日期"].dt.month.astype(str).add("月"))
    detail = current.sort_values("销售额", ascending=False)
    top_customers = (current.groupby("客户简称", as_index=False)["销售额"].sum()
                     .nlargest(10, "销售额").sort_values("销售额"))
    return [
        # 趋势只接收联动。这样点击某个时间桶不会在同比卡片中制造不对称过滤。
        edv.line(current, x="月份", y="销售额", color="大区", link=(GROUP, "in"),
                 title="月度销售趋势").unit("万"),
        edv.bar(current, x="大区", y="销售额", color="产品线", stack=True, link=GROUP,
                drill=["大区", "省份", "客户"], title="大区 × 产品线").unit("万"),
        edv.geo_map(current, region="省份", value="销售额", link=GROUP, title="各省销售额"),
        edv.pie(current, names="订单类型", values="销售额", donut=True, link=GROUP,
                title="订单类型金额构成"),
        edv.bar(top_customers, x="客户简称", y="销售额", horizontal=True, sort="asc",
                title="客户销售额前 10", subtitle="侧栏筛选后的快照，不参与图内联动").unit("万"),
        edv.table(
            detail,
            columns=["下单日期", "大区", "省份", "客户", "订单类型", "销售额", "已回款", "应收余额"],
            title="销售明细 · 按销售额降序", subtitle="合计只统计当前显示的行",
            limit=20, total=True, index=True, bar="销售额", link=GROUP,
            max_rows=len(detail), height=510,
        ),
    ]


def main():
    st.set_page_config(page_title="销售经营分析 · eazy_data_viz", layout="wide")
    st.title("销售经营分析看板")
    st.caption("演示口径：先读本期与同期 KPI，再从区域和订单类型定位变化，最后核对明细。")
    try:
        raw = load_data(DATA, DATA.stat().st_mtime_ns)
    except (OSError, ValueError) as exc:
        st.error(f"无法读取演示数据：{exc}")
        st.stop()

    last = raw["下单日期"].max().date()
    first_of_year = last.replace(month=1, day=1)
    with st.sidebar:
        st.header("本期范围")
        date_range = st.date_input("下单日期", value=(first_of_year, last),
                                   min_value=first_of_year, max_value=last)
        selected = {}
        for label in ("大区", "产品大类", "订单类型"):
            selected[label] = st.multiselect(label, sorted(raw[label].dropna().unique()))
        palette = st.selectbox("配色方案", edv.palette.names())
        theme = st.radio("主题", ["light", "dark"], horizontal=True)
        v2 = edv.streamlit_available()
        capture = st.checkbox("向 Python 回传图表点击", disabled=not v2)
        st.caption("当前演示数据不用于生产经营结论。")

    if len(date_range) != 2:
        st.info("请选择本期开始和结束日期。")
        st.stop()
    for col, values in selected.items():
        if values:
            raw = raw.loc[raw[col].isin(values)]
    current, joined, (base_start, base_end), has_base = reporting_frames(raw, *date_range)
    if current.empty:
        st.warning("所选条件没有本期数据，请调整左侧筛选。")
        st.stop()

    st.write(f"本期 **{date_range[0]} 至 {date_range[1]}** · 基期 **{base_start} 至 {base_end}**")
    if not has_base:
        st.info("当前侧栏条件无基期数据，本次只显示本期值。")
    st.caption("点区域、地图省份或订单类型，KPI 将按同一条件重算两期。"
               "侧栏筛选会重跑页面；普通图内筛选默认只在浏览器执行。")
    board = kpis(joined, has_base) + charts_for(current)
    options = dict(theme=theme, palette=palette, card_style="card", hints=True, grid=(5, 4),
                   layout=[[1, 1]] * 4 + [[1, 2]] * 4 + [[1, 4], [1, 4]])

    def on_click():
        st.session_state["sales_clicks"] = st.session_state.get("sales_clicks", 0) + 1

    if v2:
        result = edv.streamlit_dashboard(board, key="sales-demo", **options,
                                        on_select=on_click if capture else None)
        if capture and result.select:
            st.write("Python 收到的点击", result.select)
    else:
        edv.dashboard(*board, **options).show()


if __name__ == "__main__":
    main()
