# `suggest` — 让大模型帮你选图并生成源码

> `suggest(df, aspect)`：先用 `datadesc` 生成数据说明，再让大模型从框架全部“数据驱动”图表里
> 选一张或一组（KPI 卡片 / 下钻 / 联动看板），自动校验列名 / 聚合方式并出图；返回的
> `Suggestion` 里带着一段**和这组图等价的 Python 源码**，方便复制回项目里替换。
> 适合：拿到一份陌生数据、只知道「想对比什么」但不确定该用哪种图；给业务同学做自助分析。
> 不适合：对图表参数有精确要求、需要完全离线/无网络的场景（此时直接调图表函数）。

## 函数签名

```python
eazy_data_viz.suggest(
    df,
    aspect: str,
    *,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    data_desc: Optional[str] = None,
    show: Optional[bool] = None,
    var_name: str = "df",
    palette: Optional[str] = None,
    theme: Optional[str] = None,
    timeout: Optional[float] = None,
    max_rows: int = 20000,
) -> Suggestion
```

相关的三个辅助函数：

```python
eazy_data_viz.init_llm(api_key=None, *, model=None, base_url=None,
                       temperature=None, timeout=None) -> LLMConfig
eazy_data_viz.llm_config() -> LLMConfig          # 返回脱敏后的当前配置
eazy_data_viz.describe_dataframe(df, *, max_rows=20000,
                                 max_chars=9000, include_prompt=False) -> str
```

## 参数总览

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `df` | DataFrame | 必填 | 要分析的数据；不会修改原表，只取前 `max_rows` 行做结构描述 |
| `aspect` | str | 必填 | 想分析的方向，自然语言即可，如「对比各大区销售额」「看月度趋势」 |
| `api_key` | str \| None | `None` | 本次调用的大模型 Token；省略时用 `init_llm()` / 环境变量 / `st.secrets` |
| `model` | str \| None | `None` | 模型名，默认 `deepseek-chat`；换服务时配合 `base_url` |
| `base_url` | str \| None | `None` | OpenAI 兼容的 API 根地址，默认 `https://api.deepseek.com` |
| `data_desc` | str \| None | `None` | 自定义数据说明；不传时自动调用 `describe_dataframe(df)` |
| `show` | bool \| None | `None` | `None` = 在 Streamlit 中自动展示、脚本中不展示；`True/False` 强制 |
| `var_name` | str | `"df"` | 生成源码里使用的 DataFrame 变量名，方便粘贴回自己的脚本 |
| `palette` | str \| None | `None` | 配色库名（google / antd / tableau / carbon / echarts / morandi / tailwind） |
| `theme` | str \| None | `None` | `"light"` / `"dark"`；只在黑暗主题时把 `theme=` 写进源码 |
| `timeout` | float \| None | `None` | 单次 API 请求超时秒数，默认 90 |
| `max_rows` | int | `20000` | 送给 datadesc 的最大行数（只影响描述，不影响出图数据） |

## 参数详解

### `df`

任意 `pandas.DataFrame`（也接受能转成 DataFrame 的结构）。只读取前 `max_rows` 行做结构描述，
不会修改原表。列名建议是中文短名，模型对「大区 / 渠道 / 销售额 / 月份」这类语义明确的列名选型更准。

### `aspect`

一句话描述想看的分析方向，越具体越好：

- 好：`"对比各大区、各渠道的销售额，并按产品拆分"`
- 好：`"看月度销售额趋势，标出 618 和双 11"`
- 一般：`"分析一下"`（没有给维度 / 度量，模型只能猜）

选型会同时参考数据说明里的列类型：数值列当度量、时间列当趋势轴、低基数分类列当维度。

### `api_key`

本次调用使用的 Token。省略时按下面的解析顺序查找；如果只是想临时覆盖，
传参比改全局配置更安全。

### `model`

模型名。默认 `deepseek-chat`。DeepSeek 还提供 `deepseek-reasoner`（更慢、更贵，但选型更稳）；
换 OpenAI 兼容服务时，`model` 与 `base_url` 要一起改。

### `base_url`

API 根地址，默认 `https://api.deepseek.com`。库会自动补 `/chat/completions`；
已经以 `/chat/completions` 结尾时不再重复拼接。常见值：

| 服务 | base_url |
| --- | --- |
| DeepSeek | `https://api.deepseek.com` |
| OpenAI | `https://api.openai.com/v1` |
| 本地 vLLM / Ollama | `http://localhost:8000/v1` |

### `data_desc`

自定义数据说明，会原样拼进提示词。适合：

- 已经有内部字段字典 / 指标口径文档；
- 数据敏感，不想让 datadesc 扫描（但仍需把必要字段告诉模型）；
- 调试提示词，想固定输入。

不传时自动调用 `describe_dataframe(df)`。

### `show`

`None`（默认）表示自动：在 Streamlit 里立即展示，在脚本 / 笔记本里不展示，只返回对象。
显式 `True` 强制展示，`False` 强制不展示。批量生成多张图时建议传 `False`，自己控制展示顺序。

### `var_name`

生成源码里使用的 DataFrame 变量名，默认 `"df"`。你项目里如果叫 `sales_df`，
传 `var_name="sales_df"`，复制出去的代码就不用再改。

### `palette`

配色库名，作用等同 `Chart.palette(name)`：`google` / `antd` / `tableau` / `carbon` /
`echarts` / `morandi` / `tailwind`。不传时跟随页面默认配色。配色名非法时会在 `.warnings`
里提示并忽略。

### `theme`

`"light"` / `"dark"`。只影响生成的 `Chart`；`dark` 会额外把 `theme="dark"` 写进源码，
`light` 不写（保持源码简洁）。

### `timeout`

单次 HTTP 请求超时秒数，默认 90。模型选型通常 2–10 秒；网络慢或使用推理模型时可调大。

### `max_rows`

送给 datadesc 的最大行数，默认 20000。只影响「数据说明」的采样量，不影响实际出图时
使用的行数（出图仍用完整 `df`，受各图表自己的 `max_rows` 限制）。

## API Token 的解析顺序

1. `suggest(..., api_key="sk-...")`
2. `edv.init_llm("sk-...")` 设置的全局配置
3. 环境变量 `DEEPSEEK_API_KEY` / `OPENAI_API_KEY` / `EDV_API_KEY`
4. Streamlit `st.secrets` 里的同名键

都没有时抛 `SuggestError`，并提示 `edv.init_llm("sk-...")` 或设置环境变量。

## 返回对象 `Suggestion`

| 字段 / 方法 | 说明 |
| --- | --- |
| `.charts` | 生成好的 `Chart` 对象列表（单图时长度为 1） |
| `.chart` | 第一张 `Chart`，单图场景可直接当旧版 `.chart` 用 |
| `.chart_type` | 第一张图的类型名，如 `"bar"`、`"kpi"` |
| `.code` | 与这组图等价的 Python 源码，`var_name` 已替换成指定变量名；多图用 `edv.show(...)` |
| `.title` / `.desc` / `.cols` | 多图看板的标题、说明、列数 |
| `.plan` | 大模型最终采用的计划：单图 `{chart, params, title, subtitle, reason}`，多图 `{title, desc, cols, charts, reason}`（已校验/回填） |
| `.description` | 实际送给大模型的数据说明 |
| `.reason` | 模型给出的选图理由 |
| `.warnings` | 回退 / 自动补列等告警列表 |
| `.show(show_code=True, show_reason=True)` | 展示图表；Streamlit 中同时用 `st.code` 展示源码 |
| `.to_html()` / `.save(path)` | 转 HTML / 存文件；多图时导出整页看板 |

## 支持的图表

覆盖框架里全部 **47 种数据驱动图表**：

- 对比 / 趋势：`bar` `bar_pct` `line` `area` `area_pct` `combo` `scatter`
  `histogram` `box` `heatmap` `matrix` `radar` `parallel` `lollipop` `dumbbell`
  `slope` `bump` `bullet` `target` `pareto` `waterfall` `pictorial` `progress`
  `sparkline` `trend` `quadrant` `theme_river` `calendar` `gantt` `candlestick`
- 构成 / 层级：`pie` `rose` `funnel` `pyramid` `treemap` `sunburst` `tree`
  `tile` `wordcloud`
- 流向 / 地理：`sankey` `graph` `map_flow` `geo_map` `map_bubble`
- 指标卡 / 表格：`kpi` `group_kpi` `table`

其中 `gauge` / `ring_progress` 是标量输入（没有 `data` 参数），`beijing_map` 是
北京专用简写，因此不参与自动选图。

多图看板一次最多 4 张（`MAX_CHARTS`），同一 `link` 的图表放在同一个看板里会联动；
下钻用 `drill=["大区","省份","城市"]`，支持逐级点击。模型返回中文图名
（如「柱状图」「雷达图」）也会被映射到对应函数；返回不支持的图、列名不存在、
聚合方式非法时，会自动修正并写入 `.warnings`；实在无法生成时回退到
`bar`（没有分类列则回退到 `table`）。

## 完整示例

### 示例 1：Streamlit 里一键出图 + 复制源码

```python
import streamlit as st
import eazy_data_viz as edv

edv.init_llm(st.secrets["DEEPSEEK_API_KEY"])

df = edv.sample_df()
aspect = st.text_area("想分析什么？", "对比各大区、各渠道的销售额")

if st.button("生成"):
    result = edv.suggest(df, aspect)
    result.show()                     # 图 + 下方 st.code(result.code)
```

### 示例 2：脚本里只拿源码

```python
import eazy_data_viz as edv

result = edv.suggest(
    edv.sample_df(),
    "看月度销售额趋势，按渠道拆分",
    var_name="sales_df",
    show=False,
)
print(result.code)
```

输出类似：

```python
import eazy_data_viz as edv

# sales_df 换成你自己的 DataFrame 变量名即可
chart = edv.line(
    sales_df,
    x="月份",
    y="销售额",
    color="渠道",
)
chart.show()
```

### 示例 3：换 OpenAI / 其它兼容服务

```python
edv.init_llm(
    "sk-...",
    model="gpt-4o-mini",
    base_url="https://api.openai.com/v1",
)
```

## 常见问题

**Q1：调用会修改我的 DataFrame 吗？**
不会。内部只做 `head(max_rows)` 写临时 CSV 供 datadesc 读取，临时文件用完即删。

**Q2：必须联网吗？**
是。`suggest` 需要调用大模型；纯离线场景请直接用 `edv.bar(...)` 等图表函数。
如果只是想复用已生成的结果，可以缓存 `Suggestion.code`。

**Q3：为什么生成的图和模型说的不完全一样？**
列名或类型不合法时会被自动修正（例如分类列被当成 `y` 会换成数值列），
具体改动都记录在 `.warnings` 里；`.plan` 是最终实际执行的参数。

**Q4：`datadesc` 是什么？**
项目内置的一份数据画像工具（`eazy_data_viz/_datadesc.py`），负责输出字段类型、枚举值、
范围、关系约束等；`suggest` 用它把 DataFrame 变成大模型能读的说明。

## 相关

- [`Chart` 对象与公共参数](README.md)
- [选图决策表](../guides/10-chart-selection.md)
- [Streamlit 集成](../guides/07-streamlit.md)
