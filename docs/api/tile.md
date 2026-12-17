# `tile`：指标瓦片图

用紧凑的卡片呈现一组分类指标。

## 函数签名

```python
easy_data_viz.tile(
    data,
    names=None,
    values=None,
    *,
    agg=None,
    sort=None,
    top_n=None,
    title=None,
    subtitle=None,
    fmt='compact',
    height=360,
    abs_height=False,
    theme='light',
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `names` | 类目列名，None 时自动挑分类列 |
| `values` | 数值列名，None 时统计记录数 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序偏好（当前版本瓦片固定按值降序，见下文） |
| `top_n` | 只保留前 N 个类目（当前版本瓦片不截断，见下文） |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

瓦片用于快速浏览，不是分块面积编码的矩形树图；需要看层级和面积占比时用 [treemap](treemap.md)。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.tile(df, names="大区", values="销售额")
chart.save("tile.html")
```

## 继续阅读

[`group_kpi`](group_kpi.md) · [`treemap`](treemap.md) · [运行仓库示例](../../examples/charts/tile.py)
