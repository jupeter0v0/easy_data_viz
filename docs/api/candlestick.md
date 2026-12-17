# `candlestick`：K 线图

显示每期的开盘、收盘和高低区间。

## 函数签名

```python
easy_data_viz.candlestick(
    data,
    date,
    open,
    high,
    low,
    close,
    *,
    title=None,
    subtitle=None,
    xtitle=None,
    ytitle=None,
    xlim=None,
    ylim=None,
    fmt='compact',
    height=420,
    abs_height=False,
    theme='light',
    legend=False,
    labels=False,
    zoom='auto',
    link=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `date` | 日期/周期列（横轴） |
| `open` | 开盘价列 |
| `high` | 最高价列 |
| `low` | 最低价列 |
| `close` | 收盘价列 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `xtitle` | 覆盖横轴标题。 |
| `ytitle` | 覆盖纵轴标题。 |
| `xlim` | 横坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `ylim` | 纵坐标数值轴范围 `(下限, 上限)`；类目轴不使用该范围。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `legend` | 是否显示图例 |
| `labels` | 是否显示数据标签 |
| `zoom` | 缩放/漫游 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

先准备每期一行的 OHLC 数据；不要把四列分别用日均值替代。检查 `low <= min(open, close)` 与 `max(open, close) <= high`。

## 完整示例

```python
import pandas as pd
import easy_data_viz as edv

df = pd.DataFrame({
    "日期": pd.to_datetime(["2026-01-05", "2026-01-06"]),
    "开盘": [100, 103], "最高": [106, 105],
    "最低": [99, 101], "收盘": [103, 102],
})
chart = edv.candlestick(df, date="日期", open="开盘", high="最高", low="最低", close="收盘")
chart.save("candlestick.html")
```

## 继续阅读

[`line`](line.md) · [`combo`](combo.md) · [运行仓库示例](../../examples/charts/candlestick.py)
