# `follow`：跟随 KPI 选择切换度量

让看板上的图切换所用的值列和聚合方式，不用重建页面。

## 函数签名

```python
eazy_data_viz.follow(default=None) -> Follow
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `default` | 还没有选中 KPI 时可回退到的列名。 |

## 参数详解

在支持占位符的度量位置使用，不是维度。发起端是同一看板内带 `metric=` 的数据型 KPI；它和 `link` 的筛选状态是两回事。

传入 `default` 可做未选中时的回退列。页面初始化会选取第一张带指标的 KPI；这个状态在页面内生效。`follow()` 返回占位对象，不会更改 DataFrame 或计算数值。

## 完整示例

```python
import eazy_data_viz as edv

df = edv.sample_df()
edv.dashboard(
    edv.kpi(df, value="销售额", metric="sales", label="销售额"),
    edv.kpi(df, value="订单数", metric="orders", label="订单数"),
    edv.bar(df, x="大区", y=edv.follow("销售额")),
    cols=2, title="点击卡片切换口径",
).save("metric-selector.html")
```

## 继续阅读

[`kpi`](kpi.md) · [`column`](column.md)
