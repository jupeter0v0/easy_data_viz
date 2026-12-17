# `ring_progress`：环形进度

在环上表现一个指标距目标还有多远。

## 函数签名

```python
easy_data_viz.ring_progress(
    percent,
    *,
    label=None,
    max=100,
    fmt=None,
    height=None,
    abs_height=False,
    theme='light',
    title=None,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `percent` | 已完成量（分子），渲染时换算成百分比 |
| `label` | 环内副文字，也作为默认标题的兜底 |
| `max` | 目标量（分母），必须大于 0 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |

## 参数详解

传实际值与目标值，而不是传比例再套用默认 100。需要从明细随筛选重算时用 [kpi](kpi.md)。

## 完整示例

```python
import easy_data_viz as edv

chart = edv.ring_progress(72.5, max=100, label="完成进度")
chart.save("ring_progress.html")
```

## 继续阅读

[`gauge`](gauge.md) · [`progress`](progress.md) · [运行仓库示例](../../examples/charts/ring_progress.py)
