# `sparkline`：迷你趋势线

用小型曲线表现各分组的走势，不挤占太多空间。

## 函数签名

```python
easy_data_viz.sparkline(
    data,
    x,
    y,
    *,
    group,
    agg=None,
    title=None,
    subtitle=None,
    fmt='compact',
    height=260,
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
| `x` | 横轴列（通常是时间或有序类目） |
| `y` | 纵轴数值列 |
| `group` | 分组列（每行一个分组） |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

适合看形状而不是精确读数；若分组太多，应先选重点或换 [line](line.md)，运行时对分组数量有限制。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.sparkline(df, x="月份", y="销售额", group="渠道")
chart.save("sparkline.html")
```

## 继续阅读

[`line`](line.md) · [`kpi`](kpi.md) · [运行仓库示例](../../examples/charts/sparkline.py)
