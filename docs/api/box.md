# `box`：箱线图

对比分组内原始测量的中位数、离散程度和异常点。

## 函数签名

```python
eazy_data_viz.box(
    data,
    x=None,
    y=None,
    *,
    title=None,
    subtitle=None,
    ytitle=None,
    fmt='compact',
    height=380,
    abs_height=False,
    theme='light',
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 分组维度列（可省略） |
| `y` | 数值列（可省略，仅单数值列时自动） |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `ytitle` | 覆盖纵轴标题。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

输入明细值，别先聚合成每组一行。`y` 描述分布，和以平均值比较分组的柱状图不是同一口径。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.box(df, x="大区", y="销售额")
chart.save("box.html")
```

## 继续阅读

[`histogram`](histogram.md) · [`scatter`](scatter.md) · [运行仓库示例](../../examples/charts/box.py)
