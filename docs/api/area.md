# `area`：面积图

显示某个量随时间变化的规模，填充面积强调累计感。

## 函数签名

```python
eazy_data_viz.area(data, x, y, color=None, **kwargs) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `x` | 横轴列 |
| `y` | 数值列 |
| `color` | 分组列，拆成多条面积 |
| `**kwargs` | 转交给 [line](line.md) 的选项；面积填充始终开启。 |

## 参数详解

这是 `line(..., area=True)` 的简写。`**kwargs` 交给 [line](line.md)；即使传 `area=False`，这里仍会开启面积填充。

[line](line.md) 的平滑、时间排序、下钻和设置选项可直接使用。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.area(df, x="日期", y="销售额")
chart.save("area.html")
```

## 继续阅读

[`line`](line.md) · [`area_pct`](area_pct.md) · [运行仓库示例](../../examples/charts/area.py)
