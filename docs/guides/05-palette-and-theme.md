# 配色与主题

经营看板先统一含义：渠道或品类用分类色，目标用中性色，状态色留给异常或涨跌。不要同一张图用红色代表品类、另一张用相同红色代表预警。分类数太多时先控制类别数。

```python
import easy_data_viz as edv

df = edv.sample_df()
trend = edv.line(df, x="月份", y="销售额", color="渠道").palette("tableau")
edv.dashboard(trend, palette="google", theme="light").save(
    "examples/output/themed_trend.html"
)
```

可以在进程级用 `set_palette()` 设置默认值，也可以对看板传 `palette=`，或用单图 `.palette()` 局部覆盖。运行 `edv.palettes()` 查看支持的名字。浅色适合日常读报，深色可用于大屏；在目标屏幕上对比标签、数据条和信号色，不只看截图。

## 让分类颜色跟随数据

在柱图、折线、面积、散点和环图中，同一份数据的分类列按原始出现顺序分配色号。点击联动、改变排名后，同一渠道仍可用同一颜色追踪。默认海岸色板为 `coast`，可用 `palette="google"` 选取旧配色。

自动分配记录前 1,024 个不同值，类别多于色板长度会循环使用。跨数据集或排序不同的数据应使用相同的 `colors` 字典显式指定关键分类的颜色。
