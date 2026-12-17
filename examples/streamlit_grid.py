"""From the repository root: streamlit run examples/streamlit_grid.py"""
import streamlit as st
import easy_data_viz as edv

st.set_page_config(page_title="区域经营", layout="wide")
df = edv.sample_df(rows=1200)
edv.dashboard(
    edv.kpi(df, value="销售额", label="销售额", fmt="compact", height=130),
    edv.kpi(df, value="利润", label="利润", fmt="compact", height=130),
    edv.bar(df, x="大区", y="销售额", drill=["大区", "省份", "城市"], height=248),
    edv.pie(df, names="渠道", values="销售额", donut=True, height=248),
    edv.table(df, columns=["大区", "省份", "渠道", "销售额"], link="ops", height=240),
    grid=(3, 6), layout=[[1, 1, 1, 3], [1, 4, 1, 3], [2, 1, 1, 4],
                         [2, 5, 1, 2], [3, 1, 1, 6]],
    link="ops", crossfilter=True, card_style="card", title="区域经营",
).show()
