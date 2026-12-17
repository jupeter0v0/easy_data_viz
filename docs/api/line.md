# `line`：折线图

按真实顺序看时间趋势，多个系列可按渠道等维度拆分。

## 函数签名

```python
easy_data_viz.line(
    data,
    x,
    y,
    color=None,
    *,
    agg=None,
    smooth=True,
    area=False,
    markers=None,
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
    step=False,
    percent=False,
    section=None,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 横轴列（通常是时间或有序类目） |
| `y` | 数值列 |
| `color` | 分组列，拆成多条线 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `smooth` | 是否平滑曲线，默认 True |
| `area` | 折线下方填充 |
| `markers` | 数据点标记（当前版本无效） |
| `sort` | 排序：x / none / desc / asc |
| `top_n` | 只保留前 N 个类目 |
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
| `labels` | 数据点显示数值 |
| `zoom` | 类目轴缩放条 auto/True/False |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |
| `step` | 阶梯折线 |
| `percent` | 按 x 类目归一化为百分比 |
| `section` | 放进看板时的分区名称。 |

## 参数详解

使用真实日期列或排序清楚的期间字段。不要用普通字符串的字典序混排跨年月份；必要时先转换为日期或有序分类。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.line(df, x="月份", y="销售额", color="渠道")
chart.save("line.html")
```

## 继续阅读

[`area`](area.md) · [`bar`](bar.md) · [运行仓库示例](../../examples/charts/line.py)
