# `wordcloud`：词云

快速突出高频或高权重的词；不用于精确比较。

## 函数签名

```python
easy_data_viz.wordcloud(
    data,
    names=None,
    values=None,
    *,
    agg=None,
    sort=None,
    top_n=30,
    title=None,
    subtitle=None,
    fmt='compact',
    height=360,
    abs_height=False,
    theme='light',
    link=None,
    shape=None,
    max_rows=2000000,
) -> Chart
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `data` | 图表的数据源；推荐传 pandas DataFrame。 |
| `names` | 词/类目列（决定文本内容） |
| `values` | 字号权重列 |
| `agg` | 指定聚合口径；不传时使用该图对应的列登记或默认规则。 |
| `sort` | 排序方式 |
| `top_n` | 只保留前 N 项 |
| `title` | 标题；省略时可能从图表角色自动生成。 |
| `subtitle` | 副标题，可用来写筛选范围与统计口径。 |
| `fmt` | 数字显示样式，不会改变数据本身；见 [公共约定](README.md#数值与交互)。 |
| `height` | 高度（CSS 像素）。 |
| `abs_height` | 将 `height` 作为包含标题等元素的组件总高度。 |
| `theme` | 显示主题：`light` 或 `dark`。 |
| `link` | 看板内联动组；字符串用于组名，`(组名, "in"/"out"/"both")` 指定方向。 |
| `shape` | 词云形状：内置形状名（circle / cardioid / diamond / triangle / square / star / pentagon / heart）或本地图片路径 |
| `max_rows` | 嵌入浏览器的数据行数上限；支持 `None` 的函数可使用它跳过采样。 |

## 参数详解

输入应是已拆好的词或标签，不是长段文本；非正权重不会绘制。需要完整排名时另配 [bar](bar.md)。

## 完整示例

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.wordcloud(df, names="城市", values="销售额", top_n=12)
chart.save("wordcloud.html")
```

## 继续阅读

[`bar`](bar.md) · [`tile`](tile.md) · [运行仓库示例](../../examples/charts/wordcloud.py)
