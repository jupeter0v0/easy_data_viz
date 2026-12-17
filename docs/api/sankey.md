# `sankey`：桑基图

用连线宽度显示节点之间的流量。

## 函数签名

```python
easy_data_viz.sankey(
    data,
    source=None,
    target=None,
    value=None,
    *,
    path=None,
    agg=None,
    sort=None,
    top_n=None,
    title=None,
    subtitle=None,
    fmt='compact',
    height=420,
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
| `source` | 两级写法的起点列；与 `path` 互斥 |
| `target` | 两级写法的终点列；与 `path` 互斥 |
| `value` | 边的权重列（流量） |
| `path` | 多级写法的层级列，`[一级, 二级, 三级…]` |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序方式（本图不生效） |
| `top_n` | 只保留前 N 项（本图不生效） |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `legend` | 是否显示图例 |
| `labels` | 是否显示数据标签 |
| `zoom` | 缩放/漫游（本图不生效，节点本身可拖拽） |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

源和目标不能是同一节点；自环和非正权重会丢弃。多段链路上同一批流量可跨多条边出现，不能直接把所有边求和当成业务总量。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.sankey(df, source="渠道", target="产品", value="销售额")
chart.save("sankey.html")
```

## 继续阅读

[`graph`](graph.md) · [`map_flow`](map_flow.md) · [运行仓库示例](../../examples/charts/sankey.py)
