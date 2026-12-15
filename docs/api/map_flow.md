# `map_flow`：地图飞线图

把发货量或流量画成起点到终点的地理连线。

## 函数签名

```python
eazy_data_viz.map_flow(
    data,
    source,
    target,
    value=None,
    *,
    map='china',
    agg=None,
    fmt='compact',
    name_map=None,
    zoom=None,
    palette=None,
    height=460,
    abs_height=False,
    theme='light',
    title=None,
    subtitle=None,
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
| `source` | 起点区域列 |
| `target` | 终点区域列 |
| `value` | 流量数值列；省略表示统计记录数 |
| `map` | 内置地图：`china` / `world` / `beijing` |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `name_map` | 数据区域值 → 地图区域名的映射（起点、终点都生效） |
| `zoom` | 是否允许鼠标缩放、平移 |
| `palette` | 配色方案名 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `legend` | 是否显示流量色阶图例 |
| `section` | 放进看板时的分区名称。 |

## 参数详解

每行至少要有起点和终点。先统一地区名字和地理粒度，不要用门店代码代替城市名；检查 `chart.warnings` 中无法定位的节点。

## 完整示例

```python
import pandas as pd
import eazy_data_viz as edv

df = pd.DataFrame({
    "起点": ["北京", "北京", "上海"],
    "终点": ["上海", "广州", "深圳"],
    "件数": [75, 55, 38],
})
chart = edv.map_flow(df, source="起点", target="终点", value="件数")
chart.save("map_flow.html")
```

## 继续阅读

[`map_bubble`](map_bubble.md) · [`sankey`](sankey.md) · [运行仓库示例](../../examples/charts/map_flow.py)
