# `histogram`：直方图

观察连续数值的分布以及区间内样本频数。

## 函数签名

```python
easy_data_viz.histogram(
    data,
    column=None,
    *,
    bins=20,
    title=None,
    subtitle=None,
    xtitle=None,
    ytitle='频数',
    fmt='compact',
    height=360,
    abs_height=False,
    theme='light',
    labels=False,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `column` | 要画分布的数值列（可省略） |
| `bins` | 分箱数，默认 20 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `xtitle` | 覆盖横轴标题。 |
| `ytitle` | 覆盖纵轴标题。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `labels` | 标签开关（当前前端忽略） |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

`bins` 是分箱数，不是类目数。输入原始观测；若数据已按类别汇总，请用 [bar](bar.md)。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.histogram(df, column="销售额", bins=20)
chart.save("histogram.html")
```

## 继续阅读

[`box`](box.md) · [`scatter`](scatter.md) · [运行仓库示例](../../examples/charts/histogram.py)
