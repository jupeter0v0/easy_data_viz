# `treemap`：矩形树图

用嵌套面积表现分层构成，适合大小差异明显的类目。

## 函数签名

```python
easy_data_viz.treemap(
    data,
    path,
    value,
    *,
    agg=None,
    title=None,
    subtitle=None,
    fmt='compact',
    height=420,
    abs_height=False,
    colors=None,
    theme='light',
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `path` | 层级维度列表（从外到内） |
| `value` | 矩形面积的数值列 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `colors` | 给特定类目/系列指定颜色 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

面积只表达规模，不能像条形图那样准确比较接近的值。先确保要汇总的度量是非负且可加的。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.treemap(df, path=["大区", "省份"], value="销售额")
chart.save("treemap.html")
```

## 继续阅读

[`sunburst`](sunburst.md) · [`pie`](pie.md) · [运行仓库示例](../../examples/charts/treemap.py)
