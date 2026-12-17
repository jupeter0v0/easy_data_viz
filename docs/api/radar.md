# `radar`：雷达图

对比同尺度下各对象的多维轮廓。

## 函数签名

```python
easy_data_viz.radar(
    data,
    x,
    y=None,
    color=None,
    *,
    max=None,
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
    height=400,
    abs_height=False,
    theme='light',
    legend=True,
    labels=False,
    zoom=False,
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
| `x` | 指标轴列名（每个取值一根轴） |
| `y` | 数值列名（实际必传） |
| `color` | 系列列名，一个取值一个多边形 |
| `max` | 所有轴的统一上限 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 轴顺序：None / x / asc / desc |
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
| `theme` | 显示主题：`light` 或 `dark`。 |
| `legend` | 是否显示系列图例 |
| `labels` | 数值标签（本图不生效） |
| `zoom` | 缩放（本图不生效） |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

不同单位的指标需事先标准化为同一尺度；销售额、利润率、订单数不能直接同时上图。

## 完整示例

```python
import pandas as pd
import easy_data_viz as edv

df = pd.DataFrame({
    "指标": ["覆盖", "活跃", "复购"] * 2,
    "渠道": ["直营"] * 3 + ["经销"] * 3,
    "得分": [82, 69, 73, 71, 88, 62],
})
chart = edv.radar(df, x="指标", y="得分", color="渠道", max=100)
chart.save("radar.html")
```

## 继续阅读

[`parallel`](parallel.md) · [`bar`](bar.md) · [运行仓库示例](../../examples/charts/radar.py)
