# 用 AI 写 easy_data_viz 图表

## 先选对入口

| 需求 | 入口 | 是否由库发起额外模型请求 |
|---|---|---|
| 让 Codex 或其他兼容 Agent Skills 的助手选图、写代码、搭看板 | [`easy-data-viz` Skill](../.agents/skills/easy-data-viz/SKILL.md) | 不需要。生成的代码可以只调用普通图表 API。 |
| 查某个参数、签名或验证示例 | [API 索引](api/README.md) · [机器可读目录](easy_catalog.json) · [示例](../examples/README.md) | 不需要。 |

## 使用 Skill

用 Codex 打开这个仓库时，项目级技能位于 `.agents/skills/easy-data-viz/`。在支持技能选择的 Codex 客户端，可以用 `$easy-data-viz` 显式调用。在别的项目里用 Codex，把整个 `easy-data-viz` 目录复制到该项目的 `.agents/skills/`；不要仅复制 `SKILL.md`，它还会读取 `references/`。其他 Agent Skills 客户端请使用其对应的导入或安装入口。目录规范见 [Agent Skills 规范](https://agentskills.io/specification)。

示例指令：

> $easy-data-viz 用现有销售明细做成交额看板。每行是一条订单明细，订单数按订单编号去重。显示今年、去年同期和同比；点大区时重算两年指标。先用模拟数据验证，最后交付一个可离线打开的 HTML。

尽量补齐数据粒度、指标定义、时间口径、联动方向和交付格式。只用项目已有列；不能提供真实数据时，可以提供获准分享的字段字典。

同一 Streamlit 页面可以把图放在不同容器里分别调用 `.show()`；用相同的 `link` 组名就能联动。需要交付一个离线文件时，用 `edv.dashboard(...).save(...)` 把图一起导出，独立 HTML 文件或不同浏览器标签页不共享联动状态。
