# `rose`：南丁格尔玫瑰图

用扇区半径或面积突出相近类别的差异。

## 函数签名

```python
easy_data_viz.rose(
    data,
    names,
    values=None,
    *,
    donut=False,
    agg=None,
    sort='desc',
    top_n=None,
    title=None,
    subtitle=None,
    xtitle=None,
    ytitle=None,
    xlim=None,
    ylim=None,
    fmt='compact',
    height=380,
    abs_height=False,
    colors=None,
    theme='light',
    legend=True,
    labels=True,
    zoom=False,
    drill=None,
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `names` | 类目列（决定扇区名称） |
| `values` | 数值列（决定扇区半径） |
| `donut` | 是否画成环形玫瑰 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序方式 |
| `top_n` | 只保留前 N 项 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `xtitle` | 覆盖横轴标题。 |
| `ytitle` | 覆盖纵轴标题。 |
| `xlim` | 横坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `ylim` | 纵坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `colors` | 给特定类目/系列指定颜色 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `legend` | 是否显示图例 |
| `labels` | 是否显示数据标签 |
| `zoom` | 缩放/漫游 |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

不适合精确比较接近的数值。下钻是筛选式，图本身仍按 `names` 聚合；层级重绘看 [sunburst](sunburst.md)。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.rose(df, names="大区", values="销售额")
chart.save("rose.html")
```

## 继续阅读

[`pie`](pie.md) · [`sunburst`](sunburst.md) · [运行仓库示例](../../examples/charts/rose.py)
