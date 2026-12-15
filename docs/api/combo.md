# `combo`：柱线组合图

在同一时间轴叠加两种度量，如销售额与订单数。

## 函数签名

```python
eazy_data_viz.combo(
    data,
    x,
    bar=None,
    line=None,
    *,
    agg=None,
    title=None,
    subtitle=None,
    xtitle=None,
    ytitle=None,
    fmt='compact',
    height=400,
    abs_height=False,
    colors=None,
    theme='light',
    zoom='auto',
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 类目/时间轴列 |
| `bar` | 柱子的数值列 |
| `line` | 折线的数值列 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `xtitle` | 覆盖横轴标题。 |
| `ytitle` | 覆盖纵轴标题。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `colors` | 给特定类目/系列指定颜色 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `zoom` | 类目多时缩放条 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

两条数值轴尺度可能不同，须写明指标和单位，不能从两条线或柱子的交点推断比例。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.combo(df, x="月份", bar="销售额", line="订单数")
chart.save("combo.html")
```

## 继续阅读

[`line`](line.md) · [`bar`](bar.md) · [运行仓库示例](../../examples/charts/combo.py)
