# `pictorial`：象形柱状图

用图形符号替代普通柱形，表达离散类别间的数值比较。

## 函数签名

```python
easy_data_viz.pictorial(
    data,
    x,
    y=None,
    *,
    symbol='circle',
    agg=None,
    sort=None,
    top_n=None,
    title=None,
    subtitle=None,
    xtitle=None,
    ytitle=None,
    xlim=None,
    ylim=None,
    fmt='compact',
    height=380,
    abs_height=False,
    theme='light',
    legend=False,
    labels=True,
    zoom='auto',
    drill=None,
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 类目列名 |
| `y` | 数值列名，None 时统计记录数 |
| `symbol` | 填充符号形状 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序：None / x / asc / desc |
| `top_n` | 只保留前 N 项（仅写入 spec） |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `xtitle` | 覆盖横轴标题。 |
| `ytitle` | 覆盖纵轴标题。 |
| `xlim` | 横坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `ylim` | 纵坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `legend` | 图例开关（本图不渲染图例） |
| `labels` | 是否在柱顶显示数值 |
| `zoom` | 缩放开关（本图不生效） |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

符号主要为呈现服务，不会改变统计口径。需要精确读数、缩放或面向密集类目时优先 [bar](bar.md)。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.pictorial(df, x="产品", y="销售额")
chart.save("pictorial.html")
```

## 继续阅读

[`bar`](bar.md) · [`lollipop`](lollipop.md) · [运行仓库示例](../../examples/charts/pictorial.py)
