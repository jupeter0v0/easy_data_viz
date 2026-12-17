# `geo_map`：区域填色地图

以行政区为单位对比数值，适用于省级、区级或国别。

## 函数签名

```python
easy_data_viz.geo_map(
    data,
    region,
    value=None,
    *,
    map='china',
    agg=None,
    fmt='compact',
    labels=True,
    min_value=None,
    max_value=None,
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
| `region` | 区域列：省份 / 城市 / 国家名 |
| `value` | 填色数值列；省略表示统计记录数 |
| `map` | 内置地图：`china` / `world` / `beijing` |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `labels` | 是否在区域上显示名称 |
| `min_value` | 色阶下限（固定配色范围） |
| `max_value` | 色阶上限（固定配色范围） |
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
| `legend` | 是否显示右侧色阶图例 |
| `section` | 放进看板时的分区名称。 |

## 参数详解

`map` 支持 `china`、`beijing`、`world`；中国省级图不能把城市自动汇总到所属省份。异名可用 `name_map`，未匹配值查看 `chart.warnings`。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.geo_map(df, region="省份", value="销售额", map="china")
chart.save("geo_map.html")
```

## 继续阅读

[`beijing_map`](beijing_map.md) · [`map_bubble`](map_bubble.md) · [`map_flow`](map_flow.md) · [运行仓库示例](../../examples/charts/geo_map.py)
