# `kpi`：KPI 指标卡

支持静态读数、数据聚合、派生口径、期间对比和指标切换。

## 函数签名

```python
easy_data_viz.kpi(
    data=None,
    value=None,
    *,
    agg=None,
    metrics=None,
    expr=None,
    label=None,
    fmt=None,
    delta=None,
    delta_label=None,
    inverse=False,
    target=None,
    target_label=None,
    spark=None,
    spark_x=None,
    compare=None,
    metric=None,
    hint=None,
    unit=None,
    prefix=None,
    accent=0,
    height=150,
    abs_height=False,
    theme='light',
    title=None,
    subtitle=None,
    link=None,
    section=None,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | DataFrame，或作为静态卡片的整数、浮点数。 |
| `value` | 度量列名；静态卡直接在第一个位置传数字。 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `metrics` | 派生指标的零件：`{"客单价分子": ("销售额", "sum"), "客户数": ("客户号", "unique")}` |
| `expr` | 怎么把 metrics 算成一个数：`"销售额 / 客户数"`，支持 `+ - * /` 与括号 |
| `label` | 指标名 |
| `fmt` | 读数的格式，未指定时采用千分位格式。 |
| `delta` | 涨跌幅（比例或绝对值） |
| `delta_label` | 涨跌幅口径，如同比/环比 |
| `inverse` | 越小越好时下降显绿 |
| `target` | 固定数值或可加总的目标列名。列目标跟随筛选重算，设置 compare 后按本期记录加总目标，迷你走势也只使用本期记录。 |
| `target_label` | 目标标签，默认“目标” |
| `spark` | 迷你走势数值列 |
| `spark_x` | 迷你走势横轴列 |
| `compare` | 动态比较设定，例如 `{"年份": [2026, 2025], "show": "both"}`。 |
| `metric` | 给这张卡片一个指标标识，使它变成**选择器**：点它，所有 `edv.follow()` 的图换成这里的列 |
| `hint` | 底部说明小字 |
| `unit` | 数值后缀 |
| `prefix` | 数值前缀 |
| `accent` | 强调色序号 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `section` | 放进看板时的分区名称。 |

## 参数详解

`delta` 是手工传入的涨跌；动态同比用 `compare`。两期数据必须同时保留。使用同名联动组时，离线导出时放进同一看板，支持独立组件联动的 Streamlit 路径可分开渲染。使用 `metrics` 和 `expr` 时先分别聚合分子分母，再求比率。

对比字典依次写本期、基期；`show` 可设 `value`、`rate` 或 `both`。加 `period` 可按本期已出现的子期间对齐。`mode="mom"` 是相邻期对比模式。同比与联动细节见 [期间对比](../guides/17-kpi-compare.md)。

`metric` 用于单一列口径，不能和 `metrics` / `expr` 一起定义；与 [follow](follow.md) 一起使用。静态 KPI 用 `kpi(87.5, fmt="percent")`，不能用 `compare`。

## 完整示例

```python
import pandas as pd
import easy_data_viz as edv

df = pd.DataFrame({
    "年份": [2025, 2026, 2025, 2026],
    "渠道": ["直营", "直营", "经销", "经销"],
    "销售额": [80, 100, 120, 110],
})
card = edv.kpi(df, value="销售额", label="销售额",
               compare={"年份": [2026, 2025], "show": "both"}, link="sales")
bars = edv.bar(df, x="渠道", y="销售额", color="年份", yoy=True, link="sales")
edv.dashboard(card, bars, cols=1).save("sales-yoy.html")
```

## 继续阅读

[`group_kpi`](group_kpi.md) · [`follow`](follow.md) · [`column`](column.md) · [运行仓库示例](../../examples/charts/kpi.py)
