# `sunburst`：旭日图

用由内向外的圆环展示层级构成。

## 函数签名

```python
easy_data_viz.sunburst(
    data,
    path,
    value=None,
    *,
    agg=None,
    sort='desc',
    top_n=None,
    title=None,
    subtitle=None,
    xtitle=None,
    ytitle=None,
    fmt='compact',
    height=460,
    abs_height=False,
    theme='light',
    legend=False,
    labels=True,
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
| `path` | 层级列名列表（由内到外） |
| `value` | 数值列（决定扇区角度） |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序方式 |
| `top_n` | 只保留前 N 项 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `xtitle` | 覆盖横轴标题。 |
| `ytitle` | 覆盖纵轴标题。 |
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

`path` 从粗到细排列。层级太深或小类太多会使角度和标签难读，建议合并小类或查看 [tree](tree.md)。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.sunburst(df, path=["大区", "省份"], value="销售额")
chart.save("sunburst.html")
```

## 继续阅读

[`tree`](tree.md) · [`treemap`](treemap.md) · [运行仓库示例](../../examples/charts/sunburst.py)
