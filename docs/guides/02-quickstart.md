# 从 DataFrame 到第一张图

先用内置的模拟数据跑通，不需要 Excel、浏览器驱动或在线模型。

```python
import eazy_data_viz as edv

df = edv.sample_df()
chart = edv.bar(df, x="大区", y="销售额", color="渠道", stack=True)
print(chart.save("examples/output/sales_by_region.html"))
```

打开打印的文件。横轴是大区，堆叠色是渠道；一个大区有多行时，柱子展示按大区和渠道汇总后的销售额。

接入自己的 DataFrame 时，先换成对应的列名，再检查金额列能否转成数值、区域列有没有空值。库接受的是列名字符串，不是 `df["销售额"]` 这样的 Series。

- `chart.show()`：Notebook 或 Streamlit 内显示；普通脚本写临时 HTML。
- `chart.to_html()`：返回 HTML 字符串。
- `chart.save(path)`：写入你指定的路径。
- 同一 Streamlit 页面可以分别调用 `show()`，图表以同名 link 自动联动；要导出一份 HTML，先组装[驾驶舱](03-cockpit-tutorial.md)。
