# 图表实现契约：Python、JS 与宿主

适用于维护者；业务侧调用见 [API](api/README.md)。不要把内部 `spec` 结构当用户接口。

| 层 | 负责 |
| --- | --- |
| `chart.py`、`charts_extra.py`、`maps.py` | 验证列和参数、声明 roles、构造 Chart；特殊类型可能另有预处理 |
| `frame.py` | 列序列化、压缩、顺序、采样及缓存；数据的 `cols` 与 `rows` 必须对齐 |
| `render.py` | 数据引用去重、页面结构和资源、布局、静态 HTML 与 Streamlit |
| `assets/easy.js` | 注册图表、浏览器事件、主题、KPI、下钻和分享组状态 |
| `assets/easy_extra_*.js` / `easy_map.js` | 扩展图表与地图的渲染器 |

## Builder 接口

Canvas 图注册在 `EasyViz.extraBuilders[type]`，返回 ECharts option；HTML 图注册在 `EasyViz.htmlBuilders[type]`，返回标记字符串，锚点和标签等用户文本用 `U.esc()`。两者一般接受 `(spec, data, state, theme)`。参考已经实现的同类型图，再决定共享工具：`U.filteredRows()` 取筛选后行，`U.groupBy()` 做可重算聚合，`U.currentXDim()` 取下钻维度。

## 联动契约

- `link` 标识联动组；同页可有多个宿主。发送者不能仅靠内容相同的 `spec.id` 判断自身身份，要用运行时的 `U.linkSourceId(spec)`。
- 来源事件使用原始数据里的维度和值。层级下钻可带多条条件；接收端仅使用自身持有的列。
- 来源保留用于高亮的上下文；`in` 不派发筛选，`out` 不接收。单纯同步一个联动组，不应该让另一个组件触发 Python 回调。
- 除非图支持前端重算，不要标为支持接收联动。为共享 JS 工具、静态单页和 Streamlit 多组件分别写回归验证。

新增类型的操作步骤见[教程](guides/14-extend-charts.md)。修改已有类型先检查签名、当前 renderer 和相关浏览器测试。
