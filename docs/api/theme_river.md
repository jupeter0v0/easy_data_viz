# `theme_river`：主题河流图

用堆积流带展示多个系列的时间构成。

## 函数签名

```python
eazy_data_viz.theme_river(
    data,
    x,
    color,
    value=None,
    *,
    agg=None,
    sort=None,
    top_n=None,
    title=None,
    subtitle=None,
    fmt='compact',
    height=380,
    abs_height=False,
    theme='light',
    legend=True,
    labels=False,
    zoom='auto',
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 横轴列（时间或有序类目） |
| `color` | 分组列（决定色带数量） |
| `value` | 数值列（决定色带厚度） |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序方式 |
| `top_n` | 只保留前 N 项 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `legend` | 是否显示图例 |
| `labels` | 是否显示数据标签 |
| `zoom` | 缩放/漫游 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

适合发现构成变化，不适合精确读取每条流带，尤其在分组众多时。精确比较用折线，归一占比用 [area_pct](area_pct.md)。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.theme_river(df, x="月份", color="产品", value="销售额")
chart.save("theme_river.html")
```

## 继续阅读

[`area_pct`](area_pct.md) · [`line`](line.md) · [运行仓库示例](../../examples/charts/theme_river.py)
