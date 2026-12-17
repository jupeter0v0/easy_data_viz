# cockpit · 从列名生成经营看板

先选一个可以求和的指标和分组维度。提供额外列时，自动加上时间趋势、构成图和 KPI 卡片。联动、下钻和明细都在浏览器内计算。

## 函数签名

```python
easy_data_viz.cockpit(
    data,
    value,
    *,
    by,
    time=None,
    split=None,
    metrics=None,
    target=None,
    detail=None,
    title=None,
    link='cockpit',
    palette='coast',
    theme='light',
) -> Dashboard
```

## 参数总览

| 参数 | 用途 |
| --- | --- |
| `data` | 明细 DataFrame。每行对应同一统计粒度。 |
| `value` | 主指标列名，按行求和。 |
| `by` | 单个维度，或从父到子的列名列表。 |
| `time` | 趋势图和卡片迷你走势的时间列。 |
| `split` | 环图的分类列。 |
| `metrics` | 最多三个其他可加总的指标列。 |
| `target` | 数字为固定目标，列名为筛选后求和的逐行目标。 |
| `detail` | 默认列出涉及的列。指定列名列表可控制显示，False 关闭明细。 |
| `title` | 看板标题。 |
| `link` | 联动组名。同一 Streamlit 页上独立的看板请用不同组名。 |
| `palette` | 默认海岸色板 coast。 |
| `theme` | light 或 dark。 |

## 参数详解

`by=["大区", "省份", "城市"]` 将完整路径作为筛选条件。选择华东后再点直销，其他图卡和明细显示两者交集。在顶部单独移除直销筛选可保留华东。点击“全部”返回顶层，底部“重置”清除当前分析。点明细中的分类单元格可以反向筛选。

`detail` 控制展示。看板仅投影涉及的字段，隐藏的联动维度仍包含在 HTML 中，合计最多 40 列。明细默认只显示前 100 行。比率、去重、同比以及非加总指标请通过 `dashboard` 自行组合。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
edv.cockpit(
    df, "销售额", by=["大区", "省份", "城市"],
    time="月份", split="渠道", metrics=["利润", "订单数"],
).save("sales.html")
```

需要产品排名和预算达成率时，可运行[经营分析示例](../../examples/operations.py)。
