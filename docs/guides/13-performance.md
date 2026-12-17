# 性能：区分取数慢、传输大、浏览器卡

1. **取数**：在数据源按期间过滤，只取看板所需字段。Streamlit 的缓存放在读数或查询层，并让缓存键包含数据版本与筛选范围。
2. **传输**：生成文件后直接测字节数。离线版会内联运行时；大明细额外增加 HTML 大小。单页面内相同数据引用可能复用，不同 `show()` 仍分别传组件数据。
3. **渲染**：用目标机器实测首次加载、下钻和重置。分类特别多时，先限制粒度、类型数量或日期范围。
4. **准确性**：默认处理超出 `2_000_000` 行的数据时会均匀采样（参数适用范围见具体 API）；有销量、利润等需要对账的总额时不能依靠采样。`max_rows=None` 关闭样本上限，不代表浏览器适合接收全部数据。

```python
from pathlib import Path
import easy_data_viz as edv

df = edv.sample_df()
chart = edv.bar(df, x="大区", y="销售额")
path = Path(chart.save("examples/output/performance_sample.html"))
print(f"{path.stat().st_size / 1024 / 1024:.2f} MiB", chart.warnings)
```

需要跨维度互动时按仍能切片的粒度预汇总，不要先聚合到只有总数。
