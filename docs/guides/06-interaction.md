# 交互：下钻、筛选与指标切换

**下钻**改变当前图的维度层级。**联动**把点击得到的列名和值传给同一页面内的其他图。**指标切换**改变读哪个指标；它不等于给数据加维度筛选。

```python
import eazy_data_viz as edv

df = edv.sample_df()
region = edv.bar(df, x="大区", y="销售额",
                 drill=["大区", "省份", "城市"], link=("sales", "out"))
trend = edv.line(df, x="月份", y="销售额", link=("sales", "in"))
edv.dashboard(region, trend).save("examples/output/drill_and_link.html")
```

| 配置 | 作用 |
| --- | --- |
| `link="sales"` 或 `("sales", "both")` | 支持发起的图能发，也能接 |
| `("sales", "out")` | 发起，不接收 |
| `("sales", "in")` | 只接收 |

接收图的数据必须保留来源使用的实质维度及一致的值。比如只传月汇总表给趋势图，就没有可供它筛选的大区。在同一 Streamlit 页面可分别 `show()`，按同名 link 自动联动。内置 v1 回退也支持同一应用下的同源组件；手动嵌入的独立 HTML、不同页面和不同标签页不会同步。要分发一份离线文件，用 `dashboard()` 一次导出。指标选择见 [`follow()`](../api/follow.md)；不同图形能否发起联动，见[已知限制](../KNOWN_ISSUES.md)。
