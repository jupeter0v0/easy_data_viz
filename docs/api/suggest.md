# `suggest`：在运行时请模型选图

使用自然语言提出问题，生成一组图表和可复制的 Python 代码。这是可选联网功能。

## 函数签名

```python
eazy_data_viz.suggest(
    df,
    aspect,
    *,
    api_key=None,
    model=None,
    base_url=None,
    data_desc=None,
    show=None,
    var_name='df',
    palette=None,
    theme=None,
    timeout=None,
    max_rows=20000,
) -> Suggestion
```

## 参数总览

完整默认值见上方签名。

| 参数 | 用途 |
| --- | --- |
| `df` | 本地用于生成图表的数据。生成说明时只读前部样本，不会因此限制后续绘图的全部数据。 |
| `aspect` | 明确说明要对比什么，避免在提示里放客户名等敏感值。 |
| `api_key` | 当前请求的服务 Token；不要硬编码到示例或提交到版本库。 |
| `model` | 覆盖本次请求使用的模型；与服务地址、Token 相匹配。 |
| `base_url` | 目标模型服务的 HTTP API 地址，默认指向 DeepSeek。 |
| `data_desc` | 非空时采用人工提供的数据说明，不自动扫描；这段说明会发给目标服务。 |
| `show` | `None` 时在 Streamlit 自动显示；`False` 只返回，`True` 强制显示。 |
| `var_name` | 生成源码里使用的数据变量名，默认 `df`。 |
| `palette` | 生成的图表使用的调色板名称。 |
| `theme` | 给生成的图表指定 `light` 或 `dark` 主题。 |
| `timeout` | 覆盖本次模型 HTTP 请求的超时秒数。 |
| `max_rows` | 自动描述最多分析的行数，不是绘图采样参数或数据脱敏设置。 |

## 参数详解

请求会把 `aspect`、数据说明及选图规则送到模型服务；不会把整个 DataFrame 或临时 CSV 文件作为请求体上传。自动描述禁用表格预览，但仍可能包含列名、枚举、统计、模式；回退描述可能含单元格示例。生产数据优先使用普通图表 API；确需联网时，先人工写好并审查 `data_desc` 与 `aspect`。

### 配置、返回值与失败处理

- 可用 `edv.init_llm(model=..., base_url=...)` 配置 OpenAI 兼容的服务，或用本次调用覆盖。默认模型与地址由 `edv.DEFAULT_MODEL`、`edv.DEFAULT_BASE_URL` 给出；Token 依次从显式参数、全局配置、环境变量、Streamlit secrets 查找。环境变量的搜索顺序是 `DEEPSEEK_API_KEY` → `OPENAI_API_KEY` → `EDV_API_KEY`，不会自动切换服务地址。调用其他服务时同时指定对应的 `model`、`base_url` 和 Token。
- 返回 `Suggestion`：`.charts` 是图列表，`.chart` 是第一张，`.code` 是源码，`.plan` 是采用的选图方案，`.reason` 是理由，`.warnings` 是告警，`.description` 是实际用于选图的数据说明。可调用 `.show()`、`.to_html()` 或 `.save(path)`。
- 网络、鉴权等模型请求错误会抛出异常。模型方案能取回但不适用时，库才可能改选备用图。自动看板最多使用 4 张图。
- `edv.describe_dataframe(df)` 本地返回自动说明，可审查文本内容，但不要把原始业务说明打印到公共日志。`edv.llm_config()` 的 Token 已遮蔽。

## 完整示例

```python
import eazy_data_viz as edv

# 只用公开样例数据；需要有效的模型 Token，如环境变量 DEEPSEEK_API_KEY。
df = edv.sample_df()
result = edv.suggest(
    df,
    "对比大区销售额，用柱状图",
    data_desc="大区：分类列。销售额：数值列，可求和。",
    show=False,
)
print(result.code)
result.save("suggestion.html")
```

## 继续阅读

[`bar`](bar.md) · [`kpi`](kpi.md) · [安装 Agent Skill 或选择模型工作流](../AI_GUIDE.md)
