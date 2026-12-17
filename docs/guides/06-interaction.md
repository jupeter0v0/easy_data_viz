# 交互：下钻、筛选与指标切换

**下钻**改变当前图的维度层级。**联动**把点击得到的列名和值传给同一页面内的其他图。**指标切换**改变读哪个指标；它不等于给数据加维度筛选。

```python
import easy_data_viz as edv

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

## 组合多个筛选条件

```python
import easy_data_viz as edv

df = edv.sample_df()
edv.dashboard(
    edv.bar(df, x="大区", y="销售额", drill=["大区", "省份", "城市"]),
    edv.pie(df, names="渠道", values="销售额", donut=True),
    edv.kpi(df, value="销售额"),
    edv.table(df, columns=["大区", "省份", "渠道", "销售额"], link="sales"),
    link="sales", crossfilter=True, layout=[2, 2], direction="v",
).save("linked.html")
```

先选华东，再选直销。KPI 和表格只统计华东的直销记录。来源图保留自身的候选项，仍会受其他来源限制。点击明细中的分类值可继续过滤其他图。使用筛选条逐项撤回，或点重置恢复总览。

`dashboard(link="sales")` 为未指定组名的组件补上组名，保留单图已指定的方向。`crossfilter` 默认关闭，按原有方式保留一个筛选来源。要让明细使用完整联动数据，创建 `table` 时就传入 `link`。普通明细默认只嵌入 200 行，组装时无法恢复截取掉的行。`limit` 只控制屏幕显示。

热力图会同时传递行、列两个维度。散点图会传递横轴、纵轴和已配置的分类系列，坐标一致的多条记录都会保留。再次点击同一个点可清除这组条件。重置按钮也会恢复隐藏的图例。

从字段快速起步还可以直接用 [cockpit](../api/cockpit.md)。
