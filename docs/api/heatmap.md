# `heatmap`：二维热力图

让颜色表示两个分类维度交叉处的数值。

## 函数签名

```python
eazy_data_viz.heatmap(
    data,
    x,
    y,
    value,
    *,
    agg=None,
    sort=None,
    title=None,
    subtitle=None,
    xtitle=None,
    ytitle=None,
    fmt='compact',
    height=400,
    abs_height=False,
    theme='light',
    labels=False,
    max_rows=2000000,
    link=None,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 横轴维度列 |
| `y` | 纵轴维度列 |
| `value` | 格子颜色对应的数值列 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序：x / desc / asc / none |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `xtitle` | 覆盖横轴标题。 |
| `ytitle` | 覆盖纵轴标题。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `labels` | 格子内显示数值（≤60 格才生效） |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |

## 参数详解

先确认色阶是绝对值还是比例。若需要看数值变量间相关性，用 [matrix](matrix.md)，而不是拿热力图的颜色比较相关系数。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.heatmap(df, x="大区", y="产品", value="销售额")
chart.save("heatmap.html")
```

## 继续阅读

[`calendar`](calendar.md) · [`matrix`](matrix.md) · [运行仓库示例](../../examples/charts/heatmap.py)
