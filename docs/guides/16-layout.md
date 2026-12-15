# 布局：先用等宽网格，再做定制排版

默认使用 `cols=`。等宽网格足够时，不必手算像素；把 KPI 放在前面，给趋势和表格留足宽度。

```python
import eazy_data_viz as edv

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
