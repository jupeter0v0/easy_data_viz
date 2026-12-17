# `progress`：进度条列表

在同一目标量程下比较一组类别的进度。

## 函数签名

```python
easy_data_viz.progress(
    data,
    x=None,
    y=None,
    *,
    max=None,
    agg=None,
    sort='desc',
    top_n=10,
    title=None,
    subtitle=None,
    fmt='compact',
    height=340,
    abs_height=False,
    theme='light',
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 类目列名，None 时自动挑分类列 |
| `y` | 数值列名，None 时统计记录数 |
| `max` | 进度条满格对应的数值，None 时用当前最大值 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序：desc / asc / x / none |
| `top_n` | 最多显示多少行 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

统一量程前先判断组间目标是否一致；业务目标因地区不同，建议改用带目标列的 [target](target.md)。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.progress(df, x="大区", y="销售额", max=1_000_000)
chart.save("progress.html")
```

## 继续阅读

[`target`](target.md) · [`ring_progress`](ring_progress.md) · [运行仓库示例](../../examples/charts/progress.py)
