# `matrix`：相关矩阵

以热力格概览多个数值列的相关关系。

## 函数签名

```python
easy_data_viz.matrix(
    data,
    columns=None,
    *,
    max_cols=12,
    title=None,
    subtitle=None,
    fmt='compact',
    height=460,
    abs_height=False,
    theme='light',
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `columns` | 参与计算的数值列（默认全部数值列） |
| `max_cols` | 自动取列时的最大列数 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |

## 参数详解

相关性不能证明因果。配合 [scatter](scatter.md) 检查离群值、分群和非线性关系。

先对照 `columns` 与 `max_cols`：显式列适合固定报告，不指定时自动选数值列。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.matrix(df, columns=["销售额", "利润", "订单数"])
chart.save("matrix.html")
```

## 继续阅读

[`heatmap`](heatmap.md) · [`scatter`](scatter.md) · [运行仓库示例](../../examples/charts/matrix.py)
