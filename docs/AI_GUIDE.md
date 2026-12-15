# 用 AI 写 eazy_data_viz 图表

## 先选对入口

| 需求 | 入口 | 是否由库发起额外模型请求 |
|---|---|---|
| 让 Codex 或其他兼容 Agent Skills 的助手选图、写代码、搭看板 | [`eazy-data-viz` Skill](../.agents/skills/eazy-data-viz/SKILL.md) | 不需要。生成的代码可以只调用普通图表 API。 |
| 让 Streamlit 或 Python 应用的用户输入一句话，由模型即时推荐图表 | [`edv.suggest()`](api/suggest.md) | 会。调用配置的 OpenAI 兼容模型接口，默认 DeepSeek。 |
| 查某个参数、签名或验证示例 | [API 索引](api/README.md) · [机器可读目录](eazy_catalog.json) · [示例](../examples/README.md) | 不需要。 |

## 使用 Skill

用 Codex 打开这个仓库时，项目级技能位于 `.agents/skills/eazy-data-viz/`。在支持技能选择的 Codex 客户端，可以用 `$eazy-data-viz` 显式调用。在别的项目里用 Codex，把整个 `eazy-data-viz` 目录复制到该项目的 `.agents/skills/`；不要仅复制 `SKILL.md`，它还会读取 `references/`。其他 Agent Skills 客户端请使用其对应的导入或安装入口。目录规范见 [Agent Skills 规范](https://agentskills.io/specification)。

示例指令：

> $eazy-data-viz 用现有销售明细做成交额看板。每行是一条订单明细，订单数按订单编号去重。显示今年、去年同期和同比；点大区时重算两年指标。先用模拟数据验证，最后交付一个可离线打开的 HTML。

尽量补齐数据粒度、指标定义、时间口径、联动方向和交付格式。只用项目已有列；不能提供真实数据时，可以提供获准分享的字段字典。

同一 Streamlit 页面可以把图放在不同容器里分别调用 `.show()`；用相同的 `link` 组名就能联动。需要交付一个离线文件时，用 `edv.dashboard(...).save(...)` 把图一起导出，独立 HTML 文件或不同浏览器标签页不共享联动状态。

## 在应用里启用运行时 AI 选图

`suggest()` 会向模型发送分析方向、数据说明、图表目录和输出规则，不会把 DataFrame 或临时 CSV 文件作为附件上传。但默认说明可以包含真实字段名、字段样例、枚举、频率、数值范围、模式等信息；它**不保证匿名化**。本地描述会用临时 CSV，并尝试在结束时删除。需要审查时，可先单独运行 `edv.describe_dataframe(df)` 查看默认摘要；不允许传原始摘要时，显式传非空且经审核的 `data_desc`，并检查 `aspect` 中也没有敏感内容。如果不能调用模型接口，改用 Skill 或普通图表 API。

以下代码只使用内置模拟数据。运行前在环境中配置经允许的模型服务密钥，不要将密钥写入代码：

```python
import eazy_data_viz as edv

df = edv.sample_df(rows=120)
result = edv.suggest(
    df,
    "对比各大区的模拟销售额合计",
    data_desc="两个可用字段：大区（类别），销售额（数值）。",
    show=False,
)
print(result.plan)
print(result.warnings)
print(result.code)
result.save("suggestion.html")
```

`show=False` 只是不自动显示，模型请求仍会发出。接入业务前核对 `plan`、`warnings` 和图表口径；推荐方案可能因参数校验换列或回退成另一种图。需要保证外发数据最少时，也要检查 HTML 或 Streamlit 界面传给浏览器的数据，而不只看画面。

## 维护方式

Skill 与这份接入指南手工维护。函数签名、参数和示例的 JSON 索引由 `python tools/gen_ai_doc.py` 生成；运行它不会覆盖本页或 Skill。
