# `parallel`：平行坐标

看一条记录在多个数值维度的相对位置，或观察群体形态。

## 函数签名

```python
easy_data_viz.parallel(
    data,
    dims,
    *,
    color=None,
    title=None,
    subtitle=None,
    xtitle=None,
    ytitle=None,
    xlim=None,
    ylim=None,
    fmt='compact',
    height=440,
    abs_height=False,
    theme='light',
    legend=False,
    labels=False,
    zoom=False,
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `dims` | 数值维度列名列表 |
| `color` | 分色列名，按取值拆成多个系列 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `xtitle` | 覆盖横轴标题。 |
| `ytitle` | 覆盖纵轴标题。 |
| `xlim` | 横坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `ylim` | 纵坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `legend` | 是否显示系列图例 |
| `labels` | 数值标签（本图不生效） |
| `zoom` | 缩放（本图不生效） |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

每条线对应一条记录，不是按类目汇总后的合计。记录多时用有解释的抽样，避免严重重叠。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.parallel(df.head(80), dims=["销售额", "利润", "订单数"], color="大区")
chart.save("parallel.html")
```

## 继续阅读

[`scatter`](scatter.md) · [`radar`](radar.md) · [运行仓库示例](../../examples/charts/parallel.py)
