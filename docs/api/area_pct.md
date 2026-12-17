# `area_pct`：百分比堆叠面积图

观察不同产品或渠道的占比如何随时间变化。

## 函数签名

```python
easy_data_viz.area_pct(
    data,
    x,
    y,
    color=None,
    *,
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
    colors=None,
    theme='light',
    legend=True,
    labels=False,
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
| `x` | 时间/类目列名 |
| `y` | 数值列名 |
| `color` | 构成分组列名（实际必传） |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | X 轴顺序：None / x / asc / desc |
| `top_n` | 只保留前 N 项（本图不生效） |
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
| `legend` | 是否显示分组图例 |
| `labels` | 数值标签（本图不生效） |
| `zoom` | 缩放（本图不生效） |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

按每个横坐标分组归一化。占比图不表达总规模；需要同时看总量时再配一张 [line](line.md)。不建议混合正、负值。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.area_pct(df, x="月份", y="销售额", color="渠道")
chart.save("area_pct.html")
```

## 继续阅读

[`bar_pct`](bar_pct.md) · [`area`](area.md) · [运行仓库示例](../../examples/charts/area_pct.py)
