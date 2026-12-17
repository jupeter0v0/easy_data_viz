# easy_data_viz

把 pandas DataFrame 做成可交互的经营驾驶舱。用列名指定指标和维度，在浏览器里沿着“大区 → 省份 → 城市”下钻，也可以让销售趋势、KPI 和明细表随一次点击一起更新。

适合销售分析、区域经营复盘，以及需要交付独立 HTML 或嵌入 Streamlit 的内部报表。核心库无需 AI 接口。

![用示例数据生成的销售经营概览](docs/images/operations.png)

[这张图的代码](examples/operations.py) · [2.0 迁移与审查](docs/2.0-review.md)

[打开 Gallery 源文件](gallery.html) · [可运行示例](examples/README.md) · [文档](docs/README.md) · [Agent Skill](.agents/skills/easy-data-viz/SKILL.md)

## 安装并生成第一张图

```bash
git clone https://github.com/jupeter0v0/eazy_data_viz.git easy_data_viz
cd easy_data_viz
python -m pip install .
```

```python
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.bar(df, x="大区", y="销售额", color="渠道", stack=True)
chart.save("sales_by_region.html")
```

在浏览器打开 `sales_by_region.html`。图表数据和运行时默认都在文件里，收件人无需安装 Python，也不需要联网。这个文件包含送给浏览器的数据，**不能当成脱敏文件**。

## 只写字段名生成驾驶舱

```python
import easy_data_viz as edv

edv.cockpit(
    edv.sample_df(), "销售额", by=["大区", "省份", "城市"],
    time="月份", split="渠道", metrics=["利润", "订单数"],
).save("overview.html")
```

点击大区后再选渠道，指标和明细会显示两者的交集。点击明细中的分类值可反向筛选。内置模板按行求和，参数见 [cockpit](docs/api/cockpit.md)。

## 在 Streamlit 里自由排布

安装 `python -m pip install -U ".[streamlit]"`，然后运行 `python -m streamlit run examples/streamlit_grid.py`。Streamlit 1.68 起使用 `st.grid` 分配图表位置与宽度。

`grid=(1, 6), layout=[[1, 1, 1, 4], [1, 5, 1, 2]]` 表示左右两张图占 4 列和 2 列。详见[原生网格与离线布局](docs/guides/16-layout.md)。

## 把三张图连成驾驶舱

```python
import easy_data_viz as edv

df = edv.sample_df()
edv.dashboard(
    edv.kpi(df, value="销售额", label="销售额", link=("sales", "in")),
    edv.bar(df, x="大区", y="销售额", drill=["大区", "省份", "城市"], link="sales"),
    edv.line(df, x="月份", y="销售额", link=("sales", "in")),
    title="销售概览",
).save("sales_dashboard.html")
```

点一个大区，趋势和指标按当前范围重算。要同时显示本期、上期与增长率，给 KPI 传包含两期的明细，再配置 [动态同比](docs/guides/17-kpi-compare.md)。用 Streamlit 时，同一页面分开的图也会按同名 `link` 自动联动，不必套进一个 `show()`。导出成一个离线文件时用 `dashboard()`；不同页面或文件不会互相联动。

| 想完成的事 | 从哪开始 |
| --- | --- |
| 按经营问题找图和复制代码 | 本地打开仓库的 `gallery.html` |
| 做 Streamlit 页面 | `python -m pip install ".[streamlit]"`，见 [集成指南](docs/guides/07-streamlit.md) |
| 查某个函数和参数 | [API 参考](docs/api/README.md) |
| 让 Agent 选图、写代码和验证 | [easy-data-viz Skill](docs/AI_GUIDE.md) |

[MIT 许可证](LICENSE) · [参与贡献](CONTRIBUTING.md) · [变更记录](CHANGELOG.md)
