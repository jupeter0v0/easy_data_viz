"""最小 Streamlit 看板：默认前端联动，按需把点击事件回传给 Python。"""

import streamlit as st

from _demo import edv


st.set_page_config(page_title="交互式销售速览", layout="wide")
st.title("交互式销售速览")
st.caption("点区域柱形筛选同页 KPI 和趋势。侧栏控件会重跑脚本；图表内点击默认不会。")

with st.sidebar:
    theme = st.radio("页面主题", ["light", "dark"], horizontal=True)
    palette = st.selectbox("配色", edv.palette.names())
    v2 = edv.streamlit_available()
    capture = st.checkbox(
        "向 Python 回传图表点击", disabled=not v2,
        help="开启后点击会触发 Streamlit 更新，适合需要根据选中项另外查询业务数据的场景。",
    )

df = edv.sample_df()
charts = [
    edv.kpi(df, value="销售额", label="筛选范围销售额", link="sales"),
    edv.kpi(df, value="利润", label="筛选范围利润", link="sales", accent=1),
    edv.bar(df, x="大区", y="销售额", link="sales", drill=["大区", "省份"], title="区域排名"),
    edv.line(df, x="月份", y="销售额", color="渠道", link="sales", title="月度趋势"),
]
options = dict(cols=2, theme=theme, palette=palette, card_style="card", hints=True)


def on_click():
    st.session_state["edv_click_count"] = st.session_state.get("edv_click_count", 0) + 1


if v2:
    result = edv.streamlit_dashboard(charts, key="sales-overview",
                                    on_select=on_click if capture else None, **options)
    if capture and result.select:
        st.write("Python 收到的事件", result.select)
        st.caption(f"当前会话累计回调：{st.session_state.get('edv_click_count', 0)} 次")
else:
    st.caption("当前版本没有 components v2，以下使用 HTML 嵌入；仍支持浏览器内联动。")
    edv.dashboard(*charts, **options).show()

with st.expander("查看输入数据（前 10 行）"):
    st.dataframe(df.head(10))
