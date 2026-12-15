# KPI 对比：本期、上期与区域联动

`compare={对比列: [本期值, 基期值]}` 接收包含两期的 DataFrame，不要提前把同一张表裁成仅本期。若比较“今年截至 6 月 vs 去年同期”，先从源数据控制统计窗口；也可传 `period="月份"`，用本期拥有的期间对齐基期。

```python
import pandas as pd
import eazy_data_viz as edv

df = pd.DataFrame({
    "年份": [2026, 2025, 2026, 2025],
    "大区": ["华东", "华东", "华北", "华北"],
    "销售额": [120, 100, 70, 80],
})
group = "sales"
change = edv.kpi(df, value="销售额", label="本年销售额", fmt="raw",
                 compare={"年份": [2026, 2025]}, link=(group, "in"))
prior = edv.kpi(df.loc[df["年份"].eq(2025)], value="销售额",
                label="上年销售额", fmt="raw", link=(group, "in"))
regions = edv.bar(df.loc[df["年份"].eq(2026)], x="大区", y="销售额", link=group)
edv.dashboard(change, prior, regions).save("examples/output/yoy.html")
```

初始：本年 190、上年 180；点华东：本年 120、上年 100、同比 +20%。单张对比卡目前显示主值与涨跌状态，若要稳定看到基期绝对金额，示例中额外放一张同组卡。基期为空或零不输出可比较的增长率；基期为负时，$(本期-基期)/|基期|$ 用来表达改善或下降的方向。

`mode="mom"` 配合 `period=` 可对本期数据中最后两个可用期间计算环比。有缺失月份时，倒数第二个可用期间可能不是自然意义的上一月，应先补齐或在看板标注。见 [KPI API](../api/kpi.md)。
