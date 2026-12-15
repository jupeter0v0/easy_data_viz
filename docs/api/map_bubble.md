# `map_bubble`：城市气泡地图

以气泡面积表示城市或区域处的大小。

## 函数签名

```python
eazy_data_viz.map_bubble(
    data,
    region,
    value=None,
    *,
    map='china',
    agg=None,
    size=None,
    color=None,
    fmt='compact',
    min_size=4,
    max_size=28,
    name_map=None,
    zoom=None,
    palette=None,
    height=460,
    abs_height=False,
    theme='light',
    title=None,
    subtitle=None,
    drill=None,
    link=None,
    legend=True,
    section=None,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `region` | 区域列：城市 / 省份 / 国家名 |
| `value` | 气泡数值列（tooltip 与颜色/大小映射的基准） |
| `map` | 内置地图：`china` / `world` / `beijing` |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `size` | 气泡大小指标列；省略时用 `value` 映射半径 |
| `color` | 分组列，每个取值一组气泡并进入图例 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `min_size` | 最小气泡半径（像素） |
| `max_size` | 最大气泡半径（像素） |
| `name_map` | 数据区域值 → 地图区域名的映射 |
| `zoom` | 是否允许鼠标缩放、平移 |
| `palette` | 配色方案名 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `legend` | 是否显示图例（有 `color` 分组时才有图例） |
| `section` | 放进看板时的分区名称。 |

## 参数详解

点位按名称解析。重名时尽量传完整地区名；区域填色请改用 [geo_map](geo_map.md)。出现缺点先看 `chart.warnings`。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.map_bubble(df, region="城市", value="销售额")
chart.save("map_bubble.html")
```

## 继续阅读

[`geo_map`](geo_map.md) · [`map_flow`](map_flow.md) · [运行仓库示例](../../examples/charts/map_bubble.py)
