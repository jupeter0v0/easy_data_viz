# 给库增加一种图表

1. 先选择合适的参照实现：普通 ECharts 类型看 `chart.py` / `charts_extra.py`；HTML 卡片看 `eazy_extra_html.js`；地图看 `maps.py` 与 `eazy_map.js`。
2. 从 Python 入口校验数据和列，定义 roles，返回 `Chart`。如果此图承诺联动重算，数据不能在打包时丢掉筛选所需维度。
3. 接到对应 JS builder。优先使用共享格式化、空态、主题和筛选工具；对用户字符串走现有转义路径。
4. 在 `__init__.py` 导出；新增仅靠 `spec` 和数据即可重现的测试，验证点击、空数据、特殊字符串及所声称的格式选项。
5. 补 API 页和可运行 Gallery 场景，重建产物。

```bash
python tools/build_gallery.py
python tools/gen_ai_doc.py
python tools/check_docs.py
python tests/test_eazy.py
```

[实现契约](../EXTRA_CHARTS.md) · [贡献流程](../../CONTRIBUTING.md)
