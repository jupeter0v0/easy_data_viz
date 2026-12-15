# `beijing_map`：北京区级填色地图

用十六个北京行政区比较区域度量。

## 函数签名

```python
eazy_data_viz.beijing_map(data, region='区', value=None, **kwargs) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `region` | 区名列；短名（`朝阳`）与全名（`朝阳区`）都能匹配 |
| `value` | 填色数值列；省略表示统计记录数 |
| `**kwargs` | 转交给 [geo_map](geo_map.md)，地图固定使用北京。 |

## 参数详解

这是 `geo_map(..., map="beijing")` 的简写；请先筛出北京市业务，避免其他城市的同名区误配。无法匹配的区域查看 `chart.warnings`。

## 完整示例

```python
import pandas as pd
import eazy_data_viz as edv

df = pd.DataFrame({"区": ["朝阳区", "海淀区", "通州区"], "销售额": [32, 24, 18]})
chart = edv.beijing_map(df, region="区", value="销售额")
chart.save("beijing_map.html")
```

## 继续阅读

[`geo_map`](geo_map.md) · [`map_bubble`](map_bubble.md) · [运行仓库示例](../../examples/charts/beijing_map.py) · [运行仓库示例](../../examples/charts/beijing_map.py)
