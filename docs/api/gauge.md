# `gauge`：仪表盘

在给定量程里表现一个已算好的数值。

## 函数签名

```python
eazy_data_viz.gauge(
    value,
    *,
    label=None,
    min=0,
    max=100,
    fmt='raw',
    unit=None,
    height=260,
    abs_height=False,
    theme='light',
    title=None,
    subtitle=None,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `value` | 一个可转为浮点数的读数；不是列名。 |
| `label` | 读数旁的名称 |
| `min` | 刻度下限，默认 0 |
| `max` | 刻度上限，默认 100 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `unit` | 单位后缀 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |

## 参数详解

不接受 DataFrame；需要联动、按维度聚合或动态比较时用 [kpi](kpi.md)。百分进度以 0–100 量程传入，例如传 87.5 并设 `fmt="percent"`。

## 完整示例

```python
import eazy_data_viz as edv

chart = edv.gauge(87.5, max=100, fmt="percent", label="目标达成率")
chart.save("gauge.html")
```

## 继续阅读

[`kpi`](kpi.md) · [`ring_progress`](ring_progress.md) · [运行仓库示例](../../examples/charts/gauge.py)
