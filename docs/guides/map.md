# 地图：先选行政层级，再决定编码

| 问题 | API | 所需字段 |
| --- | --- | --- |
| 各省或各国指标对比 | `geo_map()` | 省份/国家、数值；世界图使用 `map="world"` |
| 北京 16 区对比 | `beijing_map()` | 区名、数值 |
| 按城市展示量级 | `map_bubble()` | 城市、数值 |
| 按线路展示发出量 | `map_flow()` | 起点、终点、数值 |

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.geo_map(df, region="省份", value="销售额")
print(chart.warnings)
chart.save("examples/output/sales_map.html")
```

北京区级图不要直接拿全国区县列套画：同名区可能匹配错。先限定到北京市，再查 `edv.maps.known_region_keys("beijing")`。区域拼写不一致时可显式传 `name_map=`。地图运行时和地理资源默认随 HTML 交付，不需要访问在线瓦片服务。

若关注准确排名，在地图旁放条形图；对低量级、地理面积小的区域，这样更容易核对。
