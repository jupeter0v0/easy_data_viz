"""Streamlit Gallery: pick an analytical task, preview, and copy working code."""

import streamlit as st

import easy_data_viz as edv
from easy_data_viz.gallery.recipes import CATEGORIES, RECIPES, select_recipes

st.set_page_config(page_title="easy_data_viz · 选图 Gallery", page_icon="📊", layout="wide")
st.title("easy_data_viz · 选图 Gallery")
st.write("先选分析任务，再试交互并复制代码。案例使用演示数据，无需上传文件或配置模型。")

with st.sidebar:
    st.header("找到一个案例")
    category = st.selectbox("分析任务", [""] + list(CATEGORIES), format_func=lambda x: x or "全部任务")
    query = st.text_input("搜索", placeholder="如：同比、热力图、bar")
    theme = st.radio("图表主题", ["light", "dark"], horizontal=True)
    palette = st.selectbox("图表色板", [None] + edv.palettes(verbose=False),
                           format_func=lambda x: x or "案例默认配色")

matches = select_recipes(category, query)
if not matches:
    st.info("没有匹配的案例。试试函数名，或清空分类和关键词。")
    st.stop()

by_key = {recipe.key: recipe for recipe in matches}
choice = st.selectbox(f"示例 · {len(matches)} / {len(RECIPES)}", list(by_key),
                      format_func=lambda x: by_key[x].label)
case = by_key[choice]
st.subheader(case.title)
st.caption(case.note)


@st.cache_data(show_spinner=False)
def load_data():
    return edv.sample_df(rows=720)


figure = case.build(load_data())
if not isinstance(figure, edv.Dashboard):
    figure = edv.dashboard(figure, cols=1, card_style="card", hints=True)
# Theme and palette apply to this preview only, not to the app-wide registry.
figure.theme = theme
if palette:
    figure.palette = palette

with st.expander("可运行的 Python 代码"):
    st.code(case.source(), language="python")
    st.caption("代码按案例默认主题和配色生成；复制后可替换为自己的 DataFrame。")

supports_events = edv.streamlit_available()
send_events = st.checkbox("把点击事件回传给 Python", disabled=not supports_events,
                          help="仅在 Streamlit 组件 v2 可用；普通预览的联动仍由浏览器处理。")
if send_events and supports_events:
    result = edv.streamlit_dashboard(
        figure.charts, title=figure.title, cols=figure.cols, theme=figure.theme,
        palette=figure.palette, hints=figure.hints, card_style=figure.card_style,
        layout=figure.layout, direction=figure.direction, grid=figure.grid,
        key=f"gallery-events-{case.key}", on_select=lambda: None,
    )
    selected = getattr(result, "select", None)
    if selected:
        with st.expander("最近一次点击事件", expanded=True):
            st.json(selected)
    else:
        st.caption("例如在销售驾驶舱里点一个大区，即可查看回传字段。")
else:
    figure.show()

with st.expander("检查演示数据"):
    st.caption("这是通用示例销售表；行情、地图和漏斗等案例也可能在代码里自建输入。")
    st.dataframe(load_data().head(8))
