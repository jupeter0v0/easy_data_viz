# `target`：实际与目标对比图

用同一量纲直接比较销售实际与计划、产量与目标。

## 函数签名

```python
eazy_data_viz.target(
    data,
    x,
    actual,
    target=None,
    *,
    target_value=None,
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
| `actual` | 实际值数值列（柱高） |
| `target` | 目标值：列名或一个常数 |
| `target_value` | 目标常数，优先级高于 `target` |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序：x / asc / desc / none |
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
| `labels` | 是否在柱顶标数值 |
| `zoom` | 缩放条（本图不支持） |
| `drill` | 从粗到细的下钻列名，具体点击行为由图表决定。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

实际值与目标值须同单位。类目目标不同时传目标列；若目标重复出现在明细中，先聚合、去重或另建目标表。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.target(df, x="大区", actual="销售额", target_value=500_000)
chart.save("target.html")
```

## 继续阅读

[`bullet`](bullet.md) · [`progress`](progress.md) · [运行仓库示例](../../examples/charts/target.py)
