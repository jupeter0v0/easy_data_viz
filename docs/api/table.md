# `table`：明细表 / 汇总表

在图旁交付可核对的明细记录，或按维度汇总。

## 函数签名

```python
easy_data_viz.table(
    data,
    columns=None,
    *,
    groupby=None,
    limit=100,
    title=None,
    subtitle=None,
    fmt='compact',
    height=400,
    abs_height=False,
    theme='light',
    link=None,
    max_rows=None,
    total=False,
    index=False,
    bar=None,
    stripe=True,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `columns` | 要显示的列名列表；不能与 `groupby` 同用。 |
| `groupby` | 汇总定义，包含 `columns`、可选的 `value` 和 `agg`。 |
| `limit` | 最多显示的行数 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 单独的明细表默认嵌入 200 行。指定 link 或 groupby 后和图表一样，默认最多嵌入 200 万行。 |
| `total` | 明细表渲染合计行，仅汇总显示出来的记录。 |
| `index` | 最左侧序号列 |
| `bar` | 单元格数据条 |
| `stripe` | 斑马纹 |

## 参数详解

`columns` 和 `groupby` 二选一。明细模式下合计仅累加实际展示的行；汇总以进入页面的数据为准。`limit` 控制显示量，不是脱敏手段。

使用 `groupby={"columns": ["大区"], "value": "销售额", "agg": "sum"}` 汇总。省略 `value` 时只能按行数汇总。若报告要核对全部数据合计，应按业务口径单独计算，不要把截断的显示合计作总账。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.table(df, columns=["日期", "大区", "产品", "销售额"], limit=12, total=True, bar="销售额")
chart.save("table.html")
```

## 继续阅读

[`group_kpi`](group_kpi.md) · [`bar`](bar.md) · [运行仓库示例](../../examples/charts/table.py)
