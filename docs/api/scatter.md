# `scatter`：散点图 / 气泡图

查看两个数值指标的关系，并可用颜色和气泡大小加维度。

## 函数签名

```python
easy_data_viz.scatter(
    data,
    x,
    y,
    color=None,
    size=None,
    *,
    agg=None,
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
    link=None,
    legend=True,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 横轴数值列（必填） |
| `y` | 纵轴数值列（必填） |
| `color` | 分组着色列 |
| `size` | 气泡大小数值列 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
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
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `legend` | 是否显示图例 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

一个点代表传入数据的一条记录；想让一个点代表一个客户或产品，需要先按对应粒度整理一行。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.scatter(df, x="销售额", y="利润", color="渠道")
chart.save("scatter.html")
```

## 继续阅读

[`trend`](trend.md) · [`quadrant`](quadrant.md) · [运行仓库示例](../../examples/charts/scatter.py)
