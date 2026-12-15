# 配色与主题

经营看板先统一含义：渠道或品类用分类色，目标用中性色，状态色留给异常或涨跌。不要同一张图用红色代表品类、另一张用相同红色代表预警。分类数太多时先控制类别数。

```python
import eazy_data_viz as edv

df = edv.sample_df()
trend = edv.line(df, x="月份", y="销售额", color="渠道").palette("tableau")
edv.dashboard(trend, palette="google", theme="light").save(
    "examples/output/themed_trend.html"
)
```

可以在进程级用 `set_palette()` 设置默认值，也可以对看板传 `palette=`，或用单图 `.palette()` 局部覆盖。运行 `edv.palettes()` 查看支持的名字。浅色适合日常读报，深色可用于大屏；在目标屏幕上对比标签、数据条和信号色，不只看截图。
