# 搭一个能追查原因的经营驾驶舱

让首页回答三个问题：卖了多少、差异来自哪里、所选范围内怎么变化。下面的版本先不做登录、数据连接或复杂布局。

```python
import eazy_data_viz as edv

df = edv.sample_df()
group = "sales"
charts = [
    edv.kpi(df, value="销售额", label="销售额", link=(group, "in")),
    edv.kpi(df, value="利润", label="利润", link=(group, "in")),
    edv.bar(df, x="大区", y="销售额",
            drill=["大区", "省份", "城市"], link=group),
    edv.line(df, x="月份", y="销售额", link=(group, "in")),
    edv.table(df, columns=["日期", "大区", "省份", "销售额"], limit=12,
              link=(group, "in")),
]
edv.dashboard(*charts, cols=2, title="销售经营概览", card_style="card").save(
    "examples/output/cockpit_tutorial.html"
)
```

1. 打开页面，记下顶部销售额。
2. 点击大区柱，检查 KPI 和趋势是否一起收窄；再点省份，继续验证。
3. 清除联动和下钻，确认图表恢复。
4. 换成实际数据时，逐项核对指标口径。比如净销售额是否扣退货、利润取哪种口径、是否含税。

明细表的显示上限不是数据权限。导出过哪些行、哪些列，应在构建看板之前决定。更多代码见 [可运行示例](../../examples/README.md)。
