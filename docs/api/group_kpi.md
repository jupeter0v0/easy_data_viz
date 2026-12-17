# `group_kpi`：批量指标卡

用同一配置展现多个类目、多个度量，或一组手工指标。

## 函数签名

```python
easy_data_viz.group_kpi(
    data=None,
    names=None,
    values=None,
    *,
    items=None,
    agg=None,
    sort='desc',
    top_n=6,
    unit=None,
    delta=None,
    fmt='compact',
    title=None,
    subtitle=None,
    height=140,
    abs_height=False,
    theme='light',
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `names` | 分组列名，每个类目一张卡 |
| `values` | 数值列名，None 时按类目计数 |
| `items` | 手工卡片的字典列表，可为每张卡给 `label`、`value` 和 `delta` 等。 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 卡片顺序：desc / asc / 其它（保序） |
| `top_n` | 最多几张卡 |
| `unit` | 数值后缀单位（如「万元」） |
| `delta` | 同比/环比变化的小数比例（0.128 = 12.8%），标量给第 1 张、列表逐张 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |

## 参数详解

有复杂同比、每卡独立联动或切换口径要求时，分别构造 [kpi](kpi.md) 再组装看板；不要把 `group_kpi(items=...)` 的静态值当成动态聚合。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.group_kpi(df, names="大区", values="销售额")
chart.save("group_kpi.html")
```

## 继续阅读

[`kpi`](kpi.md) · [`table`](table.md) · [运行仓库示例](../../examples/charts/group_kpi.py)
