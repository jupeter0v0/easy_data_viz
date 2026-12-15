# API 参考

从下表进入函数页，查看当前签名、参数含义和可复制运行的示例。输入列名以你的 DataFrame 为准。初次使用时，先读[五分钟上手](../guides/02-quickstart.md)。

## 函数索引

| 任务 | API |
| --- | --- |
| 业务指标、目标和进度 | [kpi](kpi.md) · [group_kpi](group_kpi.md) · [gauge](gauge.md) · [ring_progress](ring_progress.md) · [target](target.md) · [bullet](bullet.md) · [progress](progress.md) |
| 时间与走势 | [line](line.md) · [area](area.md) · [area_pct](area_pct.md) · [combo](combo.md) · [sparkline](sparkline.md) · [theme_river](theme_river.md) · [calendar](calendar.md) · [gantt](gantt.md) · [candlestick](candlestick.md) |
| 类目对比、排名和贡献 | [bar](bar.md) · [bar_pct](bar_pct.md) · [lollipop](lollipop.md) · [dumbbell](dumbbell.md) · [slope](slope.md) · [bump](bump.md) · [pareto](pareto.md) · [waterfall](waterfall.md) · [pictorial](pictorial.md) |
| 构成和层级 | [pie](pie.md) · [rose](rose.md) · [funnel](funnel.md) · [pyramid](pyramid.md) · [treemap](treemap.md) · [sunburst](sunburst.md) · [tree](tree.md) · [tile](tile.md) |
| 分布与相关关系 | [scatter](scatter.md) · [trend](trend.md) · [quadrant](quadrant.md) · [histogram](histogram.md) · [box](box.md) · [heatmap](heatmap.md) · [matrix](matrix.md) · [radar](radar.md) · [parallel](parallel.md) |
| 流向、网络和地图 | [sankey](sankey.md) · [graph](graph.md) · [geo_map](geo_map.md) · [beijing_map](beijing_map.md) · [map_bubble](map_bubble.md) · [map_flow](map_flow.md) |
| 明细、文本 | [table](table.md) · [wordcloud](wordcloud.md) |
| 指标配置与选型 | [column](column.md) · [follow](follow.md) · [suggest](suggest.md) |

## 结果对象

大多数图表函数返回 `Chart`。展示、导出与组装操作如下：

| API | 用途 |
| --- | --- |
| `chart.show(open_browser=None)` | 在 Streamlit、Jupyter 或脚本中显示。脚本生成临时文件；可用 `False` 跳过打开浏览器。 |
| `chart.save(path, inline=True)` | 直接写入 HTML，返回绝对路径；默认内联脚本及所需资源。 |
| `chart.to_html(inline=True)` | 返回包含图表的 HTML，不写磁盘。 |
| `chart.palette(name)` | 只修改这张图的调色板，返回自身，支持链式调用。 |
| `chart.unit(unit)` | 对支持单位的图表指定数值量级（如 `"万"`、`1e6`）；不会修改原始数据。 |
| `chart.warnings` | 可查看提示，如记录采样、未匹配地区名；是字典，不是异常列表。 |
| `edv.dashboard(*charts, cols=2, ...)` | 返回 `Dashboard`；支持 `.show()`、`.to_html()`、`.save()`，适合导出一个多图离线 HTML。 |
| `edv.show(*charts, cols=2, ...)` | 直接展示一张图或整个看板。 |
| `edv.streamlit_dashboard(charts, ..., key=None, on_select=None)` | 显式进入 Streamlit v2 路径，可订阅点击事件；见[集成指南](../guides/07-streamlit.md)。 |

不要用 CSS 隐藏列来脱敏。HTML 仍可能包含运行时所需的明细和联动字段；分享前，先从输入表移除不应交付的列和行。

## 数值与交互

- **区分度量和维度。** 金额等可加指标通常选 `sum`；均值选 `mean`；明细行数选 `count`；去重数选 `unique` 并给出要去重的列。比率不宜按行先算后平均，详情见 [KPI 派生指标](kpi.md)。
- **区分读数和同比。** `fmt="percent"` 只展示百分号格式，读数传 `87.5` 会显示 `87.5%`；不要把 `delta=0.125` 这种同比比例的写法套到读数上。
- **区分点击动作。** `drill` 进入下一层明细；`link` 向同组组件传递筛选；`follow()` 跟随所选 KPI 的口径，和 `link` 不是同一件事。
- **共用维度列。** 联动靠列名和取值匹配。使用明细表构建各图，接收图的数据里也要保留筛选列；先把日期、分类、空值口径统一。使用 `link=("组名", "out")` 只发送、`"in"` 只接收，字符串组名默认双向。各图能否发起联动取决于图表类型；检查[参数与交互限制](../KNOWN_ISSUES.md)。
- **区分渲染边界。** 在支持独立组件联动的 Streamlit 路径中，可以分开 `.show()`，只要两图在同一页面、使用同名 `link` 组。单独导出的 HTML 文件不共享状态；需连同联动一起交付时，使用 `dashboard(...).save(path)`。

在离线 HTML 中验证组装：

```python
import eazy_data_viz as edv

df = edv.sample_df()
by_region = edv.bar(df, x="大区", y="销售额", link=("sales", "out"))
kpi = edv.kpi(df, value="销售额", label="选中区域销售额", link=("sales", "in"))
edv.dashboard(kpi, by_region, cols=1, title="区域销售概览").save("sales.html")
```

## 辅助入口

- 样例：`sample_df(rows=1500, seed=42)` 提供模拟销售明细；`help()` 打印速查表，`gallery()` 打开或启动画廊。
- 配色：`palettes()` 查看可用方案；`set_palette(name)` 修改默认配色；看板也可单独指定 `palette=`。
- 预处理缓存：`use_cache(enabled=True)`、`clear_cache(all_caches=False)`、`cache_info()` 管理项目的图表数据缓存；`cached` 优先使用 Streamlit 的数据缓存，不可用时回退到小容量的 Python LRU 缓存。详见[性能指南](../guides/13-performance.md)。
- AI：要让 Agent 帮你写代码，先看 [Agent Skill](../AI_GUIDE.md)。只有你主动调用 [`suggest`](suggest.md)，项目的运行时才会把选图提示与数据说明发给配置的模型服务。

实际安装版本与在线文档不符时，用 `inspect.signature(edv.bar)`（把 `bar` 换成实际函数名）确认入参。
