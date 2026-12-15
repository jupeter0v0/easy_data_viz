# `dumbbell`：哑铃图

为每个类目把两次观测连起来，突出差距。

## 函数签名

```python
eazy_data_viz.dumbbell(
    data,
    x,
    y1,
    y2,
    *,
    labels=None,
    series_names=None,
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
| `x` | 类目列名（画在纵轴） |
| `y1` | 第一个数值列（默认左侧/主色圆点） |
| `y2` | 第二个数值列（默认右侧/对比色圆点） |
| `labels` | `True` 标数值；传 list 等价于 `series_names` |
| `series_names` | 两个系列的名称（图例与 tooltip） |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序：x / asc / desc / none（按 `y1`） |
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
| `zoom` | 缩放条（本图不支持） |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

输入宽表，每组一行、两列同单位的度量。长表里的两个期间可先透视；多于两个期间改用 [line](line.md)。

## 完整示例

```python
import pandas as pd
import eazy_data_viz as edv

df = pd.DataFrame({"产品": ["绿茶", "红茶"], "本期": [65, 48], "上期": [47, 42]})
chart = edv.dumbbell(df, x="产品", y1="上期", y2="本期")
chart.save("dumbbell.html")
```

## 继续阅读

[`slope`](slope.md) · [`bar`](bar.md) · [运行仓库示例](../../examples/charts/dumbbell.py)
