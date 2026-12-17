# 在 Streamlit 中使用

同一页面分开的图或组件，只要 link 组名相同，就可以联动。不必用同一个 `show()`。普通筛选和下钻留在浏览器里；如果需要点图后触发 Python 再查询，再启用点击回传。

```python
import easy_data_viz as edv
import streamlit as st

st.set_page_config(page_title="销售概览", layout="wide")
df = edv.sample_df()
charts = [
    edv.bar(df, x="大区", y="销售额", link="sales"),
    edv.line(df, x="月份", y="销售额", link="sales"),
]
edv.dashboard(*charts, layout=[2], direction="v").show()
```

将代码存成 `app.py`，运行 `python -m streamlit run app.py`。`.show()` 会优先用 v2，旧环境可回退到同源 iframe，并在同页使用相同组名。独立页面、不同标签页，以及 v1 和 v2 混用，不共享筛选。显式调用 `streamlit_dashboard()` 则要求 v2；可先检查 `edv.streamlit_available()`。

需要 Python 读取事件时，为该看板传稳定且唯一的 `key`，再传一个无参 `on_select` 回调。从返回值的 `select` 属性读取 `dim`、`value` 等信息。默认没有回调，也就不会回传这类点击。数据读取很慢时，用 `st.cache_data` 缓存数据读取，并为数据版本或筛选条件设计缓存键。

[可运行的 Streamlit 示例](../../examples/README.md)

## 原生自由布局

在源码根目录运行 `python -m streamlit run examples/streamlit_grid.py`。为 `dashboard` 指定 `grid` 和 `layout` 后，`.show()` 使用原生网格和独立的 v2 组件。相同联动组共享筛选。网格仅提供一处筛选条和重置按钮。给同一页的多个看板指定不同的联动组可以隔离筛选。需要单独处理点击事件时使用 `streamlit_dashboard(..., key="区域经营", on_select=...)`。布局详见[位置、宽度与跨行](16-layout.md)。
