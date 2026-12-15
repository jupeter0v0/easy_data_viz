# 可运行示例

建议先跑 `quickstart.py`，确认能得到单图和多图 HTML，再挑跟你的使用场景最接近的脚本。

```bash
# 在仓库根目录运行
python -m pip install -e .
python examples/quickstart.py
```

生成的 HTML 在 `examples/output/`。打开文件不需要 Python 或外部模型。单文件包含渲染资源，也可能包含用于联动的行数据；不要把「离线」当成「匿名化」，对外发布前先确认数据范围。

## 按目的选脚本

| 我想做什么 | 运行 | 跑完怎么验证 |
| --- | --- | --- |
| 看单图和联动的最小写法 | `python examples/quickstart.py` | 在 `02_cockpit.html` 点大区，确认 KPI 和月度趋势变化 |
| 做经营驾驶舱 | `python examples/cockpit.py` | 点区域或渠道，两期 KPI 重算；核查明细和汇总口径 |
| 做动态同比和点击换指标 | `python examples/kpi_cards.py` | 点「利润」切换两张图的读数，再点一个大区，核对同比与去年同期绝对值 |
| 区分下钻、筛选与单向联动 | `python examples/drill_link.py` | 点大区向下看省份，用面包屑退回；明细表只接收筛选 |
| 给不同品类挑配色 | `python examples/palettes.py --theme dark` | 同一张堆叠图换色比较；不加参数可查看浅色 |
| 做北京区级离线地图 | `python examples/beijing_map_demo.py` | 点区名，订单量地图和明细同步过滤 |

`examples/charts/` 里是按图表划分的独立例子；想先预览效果，打开仓库根目录的 [Gallery](../gallery.html)。

## Streamlit

```bash
python -m pip install -e ".[streamlit]"
python -m streamlit run examples/streamlit_app.py
```

- [交互速览](streamlit_app.py)：最小应用，演示前端联动和可选的 Python 点击回调。
- [完整销售驾驶舱](streamlit_sales_demo/README.md)：日历同期、明细、地图、堆叠结构和联动口径。
- [在线选图演示](streamlit_suggest.py)：仅使用合成数据，主动点击后才调用 DeepSeek，需要 API Key。发送前可查看分析方向和数据说明，也能切换详细画像。生成的片段需要已有的 `df`。
- [Agent Skill](../.agents/skills/eazy-data-viz/SKILL.md)：给编码 Agent 提供选图、写代码和验证流程。它不是 `edv.suggest()` 的另一种调用方式，不要求 DeepSeek Key。
