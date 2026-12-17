# 数据准备：保留粒度，统一口径

先写清楚一行代表什么，再决定金额、数量、客户数是求和还是去重。月度趋势和区域下钻共用订单明细时，应保留日期、大区、省份、城市等分析维度。不要把每笔订单已重复拼入的“整单金额”再求和。

```python
import pandas as pd
import easy_data_viz as edv

df = edv.sample_df().copy()
df["日期"] = pd.to_datetime(df["日期"], errors="coerce")
df["销售额"] = pd.to_numeric(df["销售额"], errors="coerce")
bad_rows = df["日期"].isna() | df["销售额"].isna()
print("需核查的行数:", bad_rows.sum())
usable = df.loc[~bad_rows].copy()
usable["年月"] = usable["日期"].dt.to_period("M").astype(str)
edv.line(usable, x="年月", y="销售额", sort="x").save("examples/output/monthly.html")
```

- 金额含千分位、货币符号或括号负数时，先按源系统规则清洗。
- 跨年趋势用带年份的期间键；只用“1月”会把多个年份合并。
- 年度对齐与环比使用同一个一致的期间粒度。见[同比指南](17-kpi-compare.md)。
- 编码列保持文本，尤其是含前导零的物料或客户编码。
- 只保留看板需要的列和筛选维度；分享前检查实际 HTML 数据范围。
