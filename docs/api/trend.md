# `trend`：散点与趋势线

以点云和回归线一起描述两列数值的线性趋势。

## 函数签名

```python
eazy_data_viz.trend(
    data,
    x,
    y,
    color=None,
    *,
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
    legend=None,
    labels=False,
    zoom=False,
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 自变量列（横轴） |
| `y` | 因变量列（纵轴） |
| `color` | 分组列（按颜色拆成多个散点系列） |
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
| `labels` | 是否显示数据标签 |
| `zoom` | 缩放/漫游 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

趋势线不是预测或因果证据。先看离群值、样本量和分群，再解释拟合程度。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.trend(df, x="销售额", y="利润", color="产品")
chart.save("trend.html")
```

## 继续阅读

[`scatter`](scatter.md) · [`matrix`](matrix.md) · [运行仓库示例](../../examples/charts/trend.py)
