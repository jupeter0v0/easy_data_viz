# KPI 卡片：先确定口径，再确定样式

| 信息 | 实现 |
| --- | --- |
| 单个静态读数 | `kpi(数字, label=...)` |
| 当前筛选下按列汇总 | `kpi(df, value=列名, agg=..., link=...)` |
| 目标和差距 | `target=` 表达固定目标；注释清楚适用范围 |
| 同比、上年同期值 | `compare=`，见 [动态对比](17-kpi-compare.md) |
| 指标比率 | `metrics + expr`，先分别聚合分子和分母，再相除 |
| KPI 点击后切换图表指标 | KPI 的 `metric=` 配合下方图的 [`follow()`](../api/follow.md) |

```python
import easy_data_viz as edv

df = edv.sample_df()
kpi = edv.kpi(
    df, metrics={"利润": "利润", "收入": "销售额"},
    expr="利润 / 收入 * 100", label="利润率", fmt="percent",
    link=("sales", "in"),
)
edv.dashboard(kpi, edv.bar(df, x="大区", y="销售额", link="sales")).save(
    "examples/output/kpi_profit_rate.html"
)
```

`fmt="percent"` 用于显示百分数，利润率若从 `0.18` 开始，上例先乘以 100；手填的同比 `delta=0.18` 则按 18% 处理，两处口径不要混用。成本或退货率下降更好时用 `inverse=True`。需要一排指标时，先确认多个独立 `kpi()` 是否比预计算的静态 `group_kpi(items=...)` 更适合联动。

[查 KPI 参数](../api/kpi.md) · [查派生指标和指标选择器示例](../../examples/README.md)
