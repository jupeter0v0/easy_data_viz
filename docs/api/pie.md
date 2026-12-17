# `pie`：饼图 / 环图

看少量互斥类目占同一个总量的比例。

## 函数签名

```python
easy_data_viz.pie(
    data,
    names,
    values=None,
    *,
    donut=False,
    agg=None,
    sort='desc',
    top_n=None,
    title=None,
    subtitle=None,
    fmt='compact',
    height=360,
    abs_height=False,
    colors=None,
    theme='light',
    labels=True,
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `names` | 类目名称列 |
| `values` | 数值列；省略表示统计记录数 |
| `donut` | 环形图 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序参数（当前前端恒按数值降序） |
| `top_n` | 只保留前 N 项，其余合并“其他” |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `colors` | 给特定类目/系列指定颜色 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `labels` | 显示扇区标签与引导线 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

确认总量有明确定义和同一口径。不应用负值或比较大量细碎类别；排名更适合用 [bar](bar.md)。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.pie(df, names="渠道", values="销售额", donut=True)
chart.save("pie.html")
```

## 继续阅读

[`rose`](rose.md) · [`treemap`](treemap.md) · [运行仓库示例](../../examples/charts/pie.py)
