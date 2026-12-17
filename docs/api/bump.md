# `bump`：排名变化图

只看各产品或渠道的相对名次如何随时间变化。

## 函数签名

```python
easy_data_viz.bump(
    data,
    x,
    y,
    *,
    group,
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
    height=420,
    abs_height=False,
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
| `x` | 时间/期别列名（横轴） |
| `y` | 排名依据的数值列 |
| `group` | 参与排名的分组列（每个取值一条线） |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序：x（按时间排序） |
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
| `legend` | 是否显示图例 |
| `labels` | 是否在点上标**实际值**（不是名次） |
| `zoom` | 缩放条（本图不支持） |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

纵轴是名次，不是金额。要查看实际差额，可配一张趋势图或柱状图。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.bump(df, x="月份", y="销售额", group="产品")
chart.save("bump.html")
```

## 继续阅读

[`line`](line.md) · [`bar`](bar.md) · [运行仓库示例](../../examples/charts/bump.py)
