# `pareto`：帕累托图

用排序柱和累计比例找出贡献集中的少数类别。

## 函数签名

```python
eazy_data_viz.pareto(
    data,
    x,
    y=None,
    *,
    agg=None,
    top_n=None,
    cum_fmt='percent',
    sort=None,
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
    legend=False,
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
| `x` | 类目列名（画在横轴） |
| `y` | 数值列名；省略则统计记录数 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `top_n` | 只保留前 N 项（当前版本不裁剪，见详解） |
| `cum_fmt` | 累计占比（折线/tooltip）的数值格式 |
| `sort` | 排序：x / asc / desc；默认按值降序 |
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
| `labels` | 是否在柱顶标数值 |
| `zoom` | 缩放条（本图不支持） |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

用于能够加总的正向贡献。含退货冲抵等负值时，先整理口径，否则累计比例可能难以解释。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.pareto(df, x="产品", y="销售额")
chart.save("pareto.html")
```

## 继续阅读

[`bar`](bar.md) · [`waterfall`](waterfall.md) · [运行仓库示例](../../examples/charts/pareto.py)
