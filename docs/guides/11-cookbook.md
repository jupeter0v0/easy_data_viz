# 三个经营分析配方

以下用同一份演示数据，可以保存成一张离线看板。

```python
import eazy_data_viz as edv

df = edv.sample_df()
actual = edv.bullet(df, x="大区", actual="销售额", target_value=300_000,
                    title="各大区销售额对比统一演示目标")
share = edv.bar_pct(df, x="月份", y="销售额", color="渠道",
                    title="各月渠道份额")
margin = edv.kpi(df, metrics={"利润": "利润", "收入": "销售额"},
                 expr="利润 / 收入 * 100", label="利润率", fmt="percent")
edv.dashboard(margin, actual, share, cols=2, title="经营分析配方").save(
    "examples/output/cookbook.html"
)
```

统一目标只是演示。实际做达成率时，按大区和期间维护目标表，不要把每区目标复制到每笔订单再求和。利润率用利润总额除以收入总额，不要简单平均订单毛利率。再把相同导入方式换成销售明细或 ERP 示例，见[示例目录](../../examples/README.md)。
