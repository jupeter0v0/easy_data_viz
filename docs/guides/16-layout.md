# 布局：先用等宽网格，再做定制排版

默认使用 `cols=`。等宽网格足够时，不必手算像素；把 KPI 放在前面，给趋势和表格留足宽度。

```python
import easy_data_viz as edv

df = edv.sample_df()
main = edv.line(df, x="月份", y="销售额")
region = edv.bar(df, x="大区", y="销售额")
product = edv.bar(df, x="产品", y="销售额")
edv.dashboard(main, region, product, grid=(2, 2),
              layout=[[1, 2], [1, 1], [1, 1]],
              title="经营走势", card_style="card").save(
    "examples/output/layout.html"
)
```

- **流式**：`layout=[1, 2], direction="h"` 表示按方向分组，元素相加必须等于图数。
- **跨格**：`grid=(行, 列)` 提供格子；每张图用 `[占几行, 占几列]` 声明。画一份格子草图，尽量填满设计的矩形。
- **样式**：`card_style="plain"` 适合嵌入已有页面；`"card"` 有清晰边界；`"glass"` 需检查文字对比度。
- **窄屏**：布局可能随屏幕宽度重排；用实际手机或窄列验证，不要假定桌面跨度始终保持。

## 指定起始位置和宽度

每张卡用 `[起始行, 起始列, 占用行数, 占用列数]` 定位。行、列从 1 开始。下面的第一行按 4∶2 分配，第二行的表格占满 6 列。

```python
import easy_data_viz as edv

df = edv.sample_df()
edv.dashboard(
    edv.bar(df, x="大区", y="销售额", drill=["大区", "省份", "城市"]),
    edv.pie(df, names="渠道", values="销售额", donut=True),
    edv.table(df, link="sales", columns=["大区", "省份", "渠道", "销售额"]),
    grid=(2, 6), layout=[[1, 1, 1, 4], [1, 5, 1, 2], [2, 1, 1, 6]],
    link="sales", crossfilter=True, card_style="card",
).show()
```

每个区域必须在网格内且互不重叠。最多支持 24 列和 512 行。原有 `[行跨度, 列跨度]` 简写仍可使用，框架会寻找首个空位。

在 Streamlit 1.68 及以上版本，指定 `layout` 的看板通过原生 [st.grid](https://docs.streamlit.io/develop/api-reference/layout/st.grid) 渲染。框架按网格顺序放置组件，用空单元格保留指定起点。纵向流式布局按行建网格，横向布局在网格的各列中堆叠图表。可用宽度不足时 Streamlit 自动换行。窄屏下空位和跨度可能变化。

HTML 和 Notebook 复用同一份坐标，使用 CSS Grid 渲染。宽度不超过 720 像素时，自由布局重排为单列。输入数据会随组件交给浏览器，大型明细应先聚合。可运行 [Streamlit 网格示例](../../examples/streamlit_grid.py) 体验图表联动。
