# 离线交付与导出

默认用 `.save("report.html")` 输出完整页面。HTML 包含送到浏览器的字段和数据，能用文本编辑器或开发者工具读取。正式分发前，先在 Python 中删掉不该交付的客户名称、明细、价格或其他字段；不要靠隐藏列、筛选或表格显示上限做脱敏。

```python
import eazy_data_viz as edv

df = edv.sample_df()
summary = df.groupby("大区", as_index=False)["销售额"].sum()
edv.bar(summary, x="大区", y="销售额").save("examples/output/region_summary.html")
```

分发前，断网用目标浏览器打开一次，试点图、重置和切换主题。部分 ECharts 图有图片导出按钮；KPI、表格等 HTML 卡片不能依赖该按钮。多个页面重复使用同一份运行时资源时，可用 `Dashboard.save(..., inline=False)`，同时分发同目录的 `eazy_assets/`；单个 `Chart.save(..., inline=False)` 不负责复制这些资源。
