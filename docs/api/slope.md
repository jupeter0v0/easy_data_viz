# `slope`：斜率图

用两期的连线凸显各类目增减和交叉。

## 函数签名

```python
easy_data_viz.slope(
    data,
    x,
    y,
    color=None,
    *,
    group=None,
    period=None,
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
| `x` | 类目列名（每个类目一条折线） |
| `y` | 数值列名（必填，不能为 None） |
| `color` | 期别列名（决定横轴的两个位置） |
| `group` | `color` 的别名；`color` 优先 |
| `period` | 显式指定两个期别的名称 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序：x / asc / desc（按第二期值） |
| `top_n` | 只保留前 N 项（当前版本不裁剪，见详解） |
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
| `legend` | 是否显示图例（类目 >6 时自动隐藏） |
| `labels` | 是否在两个端点标数值 |
| `zoom` | 缩放条（本图不支持） |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

给 `color` 列两个可排序期间；准确表达两期对比，避免把多期趋势画成杂乱交叉线。

## 完整示例

```python
import pandas as pd
import easy_data_viz as edv

df = pd.DataFrame({
    "产品": ["红茶", "绿茶", "红茶", "绿茶"],
    "年": [2025, 2025, 2026, 2026],
    "销售额": [66, 83, 91, 77],
})
chart = edv.slope(df, x="产品", y="销售额", color="年")
chart.save("slope.html")
```

## 继续阅读

[`dumbbell`](dumbbell.md) · [`line`](line.md) · [运行仓库示例](../../examples/charts/slope.py)
