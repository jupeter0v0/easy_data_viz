# `gantt`：甘特图

按任务绘制开始和结束之间的区间。

## 函数签名

```python
easy_data_viz.gantt(
    data,
    task,
    start,
    end,
    *,
    color=None,
    agg=None,
    sort=None,
    top_n=None,
    title=None,
    subtitle=None,
    fmt='compact',
    height=420,
    abs_height=False,
    theme='light',
    legend=None,
    labels=True,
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
| `task` | 任务列（纵轴类目） |
| `start` | 开始日期列 |
| `end` | 结束日期列 |
| `color` | 分组列（决定时间条颜色与图例） |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序方式 |
| `top_n` | 只保留前 N 项 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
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

开始和结束须能解析为时间；提供同一任务的各段记录时，先确认是否应该合并。若结束早于开始，前端会互换并提示，建议先修正数据。

## 完整示例

```python
import pandas as pd
import easy_data_viz as edv

df = pd.DataFrame({
    "任务": ["需求确认", "业务验收"],
    "开始": pd.to_datetime(["2026-01-05", "2026-01-10"]),
    "结束": pd.to_datetime(["2026-01-08", "2026-01-12"]),
})
chart = edv.gantt(df, task="任务", start="开始", end="结束")
chart.save("gantt.html")
```

## 继续阅读

[`line`](line.md) · [`calendar`](calendar.md) · [运行仓库示例](../../examples/charts/gantt.py)
