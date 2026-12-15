# `funnel`：漏斗图

表现同一批对象逐阶段转化时的数量变化。

## 函数签名

```python
eazy_data_viz.funnel(
    data,
    names,
    values=None,
    *,
    agg=None,
    fmt='compact',
    height=380,
    abs_height=False,
    colors=None,
    theme='light',
    title=None,
    subtitle=None,
    labels=True,
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `names` | 阶段名称列 |
| `values` | 阶段数值列；省略表示计数 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `colors` | 给特定类目/系列指定颜色 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `labels` | 显示阶段标签（默认 True） |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

先保证阶段互有承接、计数口径一致，再谈转化率；对不相干的类别排名用 [bar](bar.md)。

## 完整示例

```python
import pandas as pd
import eazy_data_viz as edv

df = pd.DataFrame({"阶段": ["咨询", "报价", "签约"], "客户": [120, 65, 25]})
chart = edv.funnel(df, names="阶段", values="客户")
chart.save("funnel.html")
```

## 继续阅读

[`pyramid`](pyramid.md) · [`bar`](bar.md) · [运行仓库示例](../../examples/charts/funnel.py)
