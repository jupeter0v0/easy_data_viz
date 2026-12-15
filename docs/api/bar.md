# `bar`：柱状图 / 条形图

比较离散类别或多个系列的大小，可叠加或横排。

## 函数签名

```python
eazy_data_viz.bar(
    data,
    x,
    y=None,
    color=None,
    *,
    agg=None,
    stack=False,
    horizontal=False,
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
    colors=None,
    theme='light',
    drill=None,
    link=None,
    legend=True,
    labels=False,
    zoom='auto',
    max_rows=2000000,
    percent=False,
    yoy=False,
    section=None,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 类目轴列名 |
| `y` | 数值列；去重计数时可为文本列；不传则按行计数。 |
| `color` | 分组列，拆成多系列 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `stack` | 多系列堆叠到同一根柱 |
| `horizontal` | 横向柱状图 |
| `sort` | 类目排序：`asc`、`desc`、`x`、`none` 或指定排序列。 |
| `top_n` | 只保留前 N 项，其余合并“其他” |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `xtitle` | 覆盖横轴标题。 |
| `ytitle` | 覆盖纵轴标题。 |
| `xlim` | 横坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `ylim` | 纵坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `colors` | 给特定类目/系列指定颜色 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `legend` | 是否显示图例 |
| `labels` | 柱顶显示数值 |
| `zoom` | 类目轴缩放条 auto/True/False |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |
| `percent` | 将各类目中的系列值转为占比；总量对比请保留原始尺度。 |
| `yoy` | 要求指定 `color`，且该列恰有两个非空取值才显示同比。 |
| `section` | 放进看板时的分区名称。 |

## 参数详解

`y` 省略时按行计数；同比需指定恰有两个取值的 `color` 列，较大的取值作为本期。有同比口径要求时先清理该列。

普通柱用可加指标；不重复计数需用 `agg="unique"` 并传被去重列。动态指标切换使用 [follow](follow.md)，看板联动另设 `link`。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.bar(df, x="大区", y="销售额", color="渠道", stack=True)
chart.save("bar.html")
```

## 继续阅读

[`bar_pct`](bar_pct.md) · [`line`](line.md) · [`follow`](follow.md) · [运行仓库示例](../../examples/charts/bar.py)
