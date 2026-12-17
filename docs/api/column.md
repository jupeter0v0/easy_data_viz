# `column`：登记列的聚合口径

让多个图共用同一列的聚合方式，或按规则生成公式列。

## 函数签名

```python
easy_data_viz.column(**specs) -> dict
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `**specs` | 列名到聚合名称、公式表达式或 `(表达式, 聚合方式)` 的映射。 |

## 参数详解

登记影响随后创建的图，作用域是 Python 进程；用 `column_table()` 检查，用 `reset_columns()` 清空。公式列在普通图里先按行计算；交给 KPI 时，能按登记的组成口径先聚合再运算。

支持 `sum`、`mean`、`count`、`unique`、`max`、`min`、`median`。也可登记表达式，例如 `客单价="销售额/订单数"`；显式指定汇总用 `客单价=("销售额/订单数", "mean")`。普通图优先采用显式 `agg`，其次采用列登记，再使用图表默认值。返回值是当前登记表的副本。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
edv.column(销售额="sum", 产品="unique")
try:
    chart = edv.bar(df, x="大区", y="产品")
    chart.save("products-by-region.html")  # 每个大区有多少种产品
finally:
    edv.reset_columns()
```

## 继续阅读

[`kpi`](kpi.md) · [`follow`](follow.md)
