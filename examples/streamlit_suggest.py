"""在线选图演示：只用合成数据，主动展示要发送的数据描述。"""

import os

import streamlit as st

from _demo import edv


st.set_page_config(page_title="在线选图 · eazy_data_viz", layout="wide")
st.title("在线选图：让模型规划，交给 Python 画图")
st.write(
    "此演示只用合成数据，不接收上传。生成时会把分析方向和下方的数据说明发送给 "
    "DeepSeek，另外还会发送通用的图表清单与输出约定；真正的图表在当前 Python 进程中生成。"
)
st.caption("不需要外部模型时，运行 quickstart.py；让编码 Agent 写图表则可使用项目的 eazy-data-viz Skill。")

ASPECTS = (
    "比较各大区的销售额，定位贡献最大的区域",
    "对比各渠道的月度销售走势",
    "用销售额 KPI、区域对比和月度趋势做一页看板，要求跨图联动",
)
df = edv.sample_df()[["日期", "月份", "大区", "省份", "渠道", "销售额", "利润"]]


def schema_only():
    # 只发送本示例中显式列出的字段名和含义；不自动生成画像。
    return (
        "合成销售数据：每行是一条销售观测。\n"
        "日期：日期；月份：有序月份；大区、省份、渠道：分类（大区可下钻到省份）；销售额、利润：可求和的金额。"
    )


left, right = st.columns(2)
with left:
    task = st.selectbox("分析任务", ASPECTS)
    aspect = st.text_area("分析方向（不要写入敏感信息）", value=task, key=task)
    profile = st.checkbox("发送合成数据画像", value=False,
                          help="画像可能含列名、统计、类别和值示例。本选项只演示合成数据。")
    data_desc = edv.describe_dataframe(df) if profile else schema_only()
    with st.expander("预览将发送的数据说明", expanded=True):
        st.text(data_desc)
    api_key = st.text_input("DeepSeek API Key", type="password",
                            help="也可设置环境变量 DEEPSEEK_API_KEY；不会写进生成的示例代码。")
    run = st.button("发送分析方向和数据说明并选图", type="primary")

with right:
    st.subheader("本地数据预览")
    st.dataframe(df.head(10))
    st.caption("没有点击生成时不会调用模型。生成结果只对当前分析方向与数据说明有效。")

signature = (aspect.strip(), data_desc)
if run:
    st.session_state.pop("edv_suggestion", None)
    if not aspect.strip():
        st.error("先写一句分析方向。")
    elif not (api_key.strip() or os.environ.get("DEEPSEEK_API_KEY", "").strip()):
        st.error("请提供 DeepSeek API Key。")
    else:
        try:
            with st.spinner("请求模型并校验图表参数…"):
                result = edv.suggest(
                    df, aspect, data_desc=data_desc, show=False,
                    api_key=(api_key.strip() or os.environ["DEEPSEEK_API_KEY"].strip()),
                    model="deepseek-chat", base_url="https://api.deepseek.com",
                )
            st.session_state["edv_suggestion"] = (signature, result)
        except edv.SuggestError as exc:
            st.error(f"选图未完成：{exc}")

saved = st.session_state.get("edv_suggestion")
if saved and saved[0] == signature:
    result = saved[1]
    result.show()
    st.download_button("下载生成的 Python 片段", result.code, "suggested_chart.py",
                       mime="text/x-python",
                       help="运行片段前先定义 df，保留代码所用的列名。")
