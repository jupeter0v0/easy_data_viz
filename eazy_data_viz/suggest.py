# -*- coding: utf-8 -*-
"""suggest —— 让大模型帮你选对比图，并给出可直接复制的源码。

用法::

    import eazy_data_viz as edv

    edv.init_llm("sk-...")                 # 默认 DeepSeek；也可用环境变量 DEEPSEEK_API_KEY
    edv.suggest(df, "对比各大区、各渠道的销售额")   # 在 Streamlit 里会自动显示图 + 源码

它做了四件事：

1. 用内置的 ``datadesc``（vendored，来自 MIT 许可的 datadesc 1.0）把 DataFrame
   变成一份给大模型看的“数据契约”：字段类型、枚举、范围、日期、关系、质量；
2. 把你的分析方向 + 数据说明 + 本框架的图表清单一起发给大模型，
   让它在白名单里选图、选列、给聚合方式；需要时可以一次给出
   **多张图组成看板**（KPI 卡片 + 明细图，共用 ``link`` 实现联动）；
3. 严格校验模型返回的列名 / 图表名 / 下钻层级 / 联动键，缺列时自动补全，
   失败时退回 ``bar``；
4. 生成图表，并把**等价的、可直接粘贴的 Python 源码**附在图表下面。

大模型走 OpenAI 兼容的 ``/chat/completions``，默认：

* ``base_url = https://api.deepseek.com``
* ``model = deepseek-chat``

所以任何兼容 OpenAI 协议的服务（DeepSeek、OpenAI、通义、Kimi、本地 vLLM 等）
都可以用 ``init_llm(..., base_url=..., model=...)`` 接进来。
"""
from __future__ import annotations

import inspect
import json
import os
import re
import tempfile
import urllib.error
import urllib.request
from collections import OrderedDict
from dataclasses import dataclass, field, replace
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import _datadesc as _dd
from . import chart as _chart_mod
from . import charts_extra as _extra_mod
from . import maps as _maps_mod
from .chart import AGGS, FORMATS, Chart
from .frame import column_kind, ensure_frame

__all__ = [
    "suggest",
    "Suggestion",
    "init_llm",
    "llm_config",
    "describe_dataframe",
    "SuggestError",
    "LLMError",
    "DEFAULT_MODEL",
    "DEFAULT_BASE_URL",
]

DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"
DEFAULT_TIMEOUT = 90.0
MAX_CHARTS = 4

_KIND_LABEL = {"num": "数值", "time": "时间", "cat": "类别", "bool": "布尔"}


class SuggestError(RuntimeError):
    """suggest 过程中的可预期错误（参数、数据、配置）。"""


class LLMError(SuggestError):
    """调用大模型失败，或返回内容不是合法 JSON。"""


# ---------------------------------------------------------------------------
# 大模型配置
# ---------------------------------------------------------------------------
@dataclass
class LLMConfig:
    api_key: Optional[str] = None
    model: str = DEFAULT_MODEL
    base_url: str = DEFAULT_BASE_URL
    temperature: float = 0.2
    timeout: float = DEFAULT_TIMEOUT

    def masked_key(self) -> str:
        key = self.api_key or ""
        if len(key) <= 8:
            return "***" if key else ""
        return key[:4] + "..." + key[-4:]

    def endpoint(self) -> str:
        base = (self.base_url or DEFAULT_BASE_URL).rstrip("/")
        if base.endswith("/chat/completions"):
            return base
        return base + "/chat/completions"


_CONFIG = LLMConfig()


def init_llm(
    api_key: Optional[str] = None,
    *,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    temperature: Optional[float] = None,
    timeout: Optional[float] = None,
) -> LLMConfig:
    """初始化大模型配置（全局生效，只需调用一次）。

    参数
    ----
    api_key : str, 可选
        API Token。不传时依次读取环境变量 ``DEEPSEEK_API_KEY``、
        ``OPENAI_API_KEY``，以及 Streamlit 的 ``st.secrets``。
    model : str, 默认 ``deepseek-chat``
    base_url : str, 默认 ``https://api.deepseek.com``
        OpenAI 兼容服务的根地址，也可直接写到 ``/chat/completions``。
    temperature : float, 默认 0.2
    timeout : float, 默认 90 秒

    返回当前的 :class:`LLMConfig`，方便查看/复用。
    """
    global _CONFIG
    if api_key is not None and str(api_key).strip():
        _CONFIG.api_key = str(api_key).strip()
    if model:
        _CONFIG.model = str(model).strip()
    if base_url:
        _CONFIG.base_url = str(base_url).strip()
    if temperature is not None:
        _CONFIG.temperature = float(temperature)
    if timeout is not None:
        _CONFIG.timeout = float(timeout)
    return replace(_CONFIG)


def llm_config() -> LLMConfig:
    """返回当前大模型配置的副本（api_key 已脱敏）。"""
    cfg = replace(_CONFIG)
    cfg.api_key = cfg.masked_key()
    return cfg


def _streamlit_secret(name: str) -> Optional[str]:
    try:
        import streamlit as st  # noqa: F401
    except Exception:
        return None
    try:
        value = st.secrets.get(name)  # type: ignore[union-attr]
    except Exception:
        return None
    if value:
        return str(value)
    return None


def _resolve_key(api_key: Optional[str]) -> str:
    key = (api_key or "").strip()
    if key:
        return key
    key = (_CONFIG.api_key or "").strip()
    if key:
        return key
    for env in ("DEEPSEEK_API_KEY", "OPENAI_API_KEY", "EDV_API_KEY"):
        key = (os.environ.get(env) or "").strip()
        if key:
            return key
    for secret in ("DEEPSEEK_API_KEY", "OPENAI_API_KEY", "EDV_API_KEY"):
        key = _streamlit_secret(secret)
        if key:
            return key
    raise LLMError(
        "没有找到大模型 API Token。请先 `edv.init_llm(\"sk-...\")`，"
        "或设置环境变量 DEEPSEEK_API_KEY。"
    )


# ---------------------------------------------------------------------------
# 图表白名单：名称 -> 角色 / 参数
# ---------------------------------------------------------------------------
class _CannotBuild(Exception):
    pass


def _spec(
    summary: str,
    columns: Sequence[Tuple[str, Iterable[str]]] = (),
    required: Sequence[str] = (),
    options: Sequence[Tuple[str, Any]] = (),
) -> Dict[str, Any]:
    return {
        "summary": summary,
        "columns": OrderedDict((k, tuple(v)) for k, v in columns),
        "required": tuple(required),
        "options": OrderedDict(options),
    }


# 参数类型说明（options 的值）：
#   "agg" / "fmt" / "sort" / "bool" / "int" / "float" / "text" / "target" / "json"
#   以及 ("strlist", "num"|"cat"|"time"|"any") 表示列表列
_CHARTS: "OrderedDict[str, Dict[str, Any]]" = OrderedDict(
    [
        (
            "bar",
            _spec(
                "柱状图 / 条形图：比较不同类目的数值；支持分组、堆叠、横向、排序、TopN、下钻。",
                [
                    ("x", ("cat", "bool", "time")),
                    ("y", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("x",),
                [("agg", "agg"), ("stack", "bool"), ("horizontal", "bool"),
                 ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "bar_pct",
            _spec(
                "百分比堆叠柱：比较各类目内部的结构差异（占比），支持下钻。",
                [
                    ("x", ("cat", "bool", "time")),
                    ("y", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("x", "y"),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "line",
            _spec(
                "折线图：比较多个系列随时间的走势，也可按类目排序比较，支持下钻。",
                [
                    ("x", ("time", "cat")),
                    ("y", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("x", "y"),
                [("agg", "agg"), ("smooth", "bool"), ("sort", "sort"),
                 ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "area",
            _spec(
                "面积图：强调随时间变化的量级与累积对比。",
                [
                    ("x", ("time", "cat")),
                    ("y", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("x", "y"),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "area_pct",
            _spec(
                "百分比面积图：比较多个系列随时间的结构占比变化，支持下钻。",
                [
                    ("x", ("time", "cat")),
                    ("y", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("x", "y"),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "combo",
            _spec(
                "组合图：同一类目上同时对比两个数值指标（柱 + 线），例如销售额与利润率。",
                [
                    ("x", ("cat", "bool", "time")),
                    ("bar", ("num",)),
                    ("line", ("num",)),
                ],
                ("x", "bar"),
                [("agg", "agg"), ("fmt", "fmt")],
            ),
        ),
        (
            "scatter",
            _spec(
                "散点图：比较两个数值指标之间的关系，可用颜色/大小区分群体。",
                [
                    ("x", ("num",)),
                    ("y", ("num",)),
                    ("color", ("cat", "bool")),
                    ("size", ("num",)),
                ],
                ("x", "y"),
                [("agg", "agg"), ("fmt", "fmt")],
            ),
        ),
        (
            "histogram",
            _spec(
                "直方图：看一个数值列的分布形态（集中、长尾、双峰）。",
                [("column", ("num",))],
                ("column",),
                [("bins", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "box",
            _spec(
                "箱线图：比较不同类目的数值分布（中位数、四分位、离群点）。",
                [("x", ("cat", "bool")), ("y", ("num",))],
                ("y",),
                [("fmt", "fmt")],
            ),
        ),
        (
            "heatmap",
            _spec(
                "热力图：两个类目维度交叉后的数值强弱对比。",
                [
                    ("x", ("cat", "bool", "time")),
                    ("y", ("cat", "bool")),
                    ("value", ("num",)),
                ],
                ("x", "y", "value"),
                [("agg", "agg"), ("sort", "sort"), ("fmt", "fmt")],
            ),
        ),
        (
            "matrix",
            _spec(
                "相关系数矩阵：多个数值列两两相关性强弱（r 值）。",
                [],
                (),
                [("columns", ("strlist", "num")), ("max_cols", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "radar",
            _spec(
                "雷达图：多个对象在多个指标上的综合对比（长表：指标列 + 数值列 + 对象列）。",
                [
                    ("x", ("cat",)),
                    ("y", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("x", "y"),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "parallel",
            _spec(
                "平行坐标：每一行一条折线，看多个数值维度的分布/聚类，color 分组。",
                [("color", ("cat", "bool"))],
                ("dims",),
                [("dims", ("strlist", "num")), ("fmt", "fmt")],
            ),
        ),
        (
            "pie",
            _spec(
                "饼图 / 环图：比较各类目占总体的份额。",
                [("names", ("cat", "bool")), ("values", ("num",))],
                ("names",),
                [("donut", "bool"), ("agg", "agg"), ("sort", "sort"),
                 ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "rose",
            _spec(
                "玫瑰图：各类目占比的另一种环形表达，支持下钻。",
                [("names", ("cat", "bool")), ("values", ("num",))],
                ("names",),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "funnel",
            _spec(
                "漏斗图：流程各环节的转化/流失对比。",
                [("names", ("cat", "bool")), ("values", ("num",))],
                ("names",),
                [("agg", "agg"), ("fmt", "fmt")],
            ),
        ),
        (
            "pyramid",
            _spec(
                "金字塔图：层级/性别等两类构成的对比，支持下钻。",
                [("names", ("cat", "bool")), ("values", ("num",))],
                ("names",),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "treemap",
            _spec(
                "矩形树图：多层级构成，path 从粗到细给出层级列。",
                [("path", ("cat", "bool")), ("value", ("num",))],
                ("path",),
                [("agg", "agg"), ("path", ("strlist", "cat")), ("fmt", "fmt")],
            ),
        ),
        (
            "sunburst",
            _spec(
                "旭日图：多层级占比，path 从内到外给出层级列。",
                [("path", ("cat", "bool")), ("value", ("num",))],
                ("path",),
                [("agg", "agg"), ("path", ("strlist", "cat")), ("fmt", "fmt")],
            ),
        ),
        (
            "tree",
            _spec(
                "树图：层级结构的流量/规模展示，path 给出层级列。",
                [("path", ("cat", "bool")), ("value", ("num",))],
                ("path",),
                [("agg", "agg"), ("path", ("strlist", "cat")), ("fmt", "fmt")],
            ),
        ),
        (
            "tile",
            _spec(
                "瓦片图：每个类目一个方块，颜色深浅比较数值大小。",
                [("names", ("cat", "bool")), ("values", ("num",))],
                ("names",),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "wordcloud",
            _spec(
                "词云：按数值大小显示类目词的权重（names + values）。",
                [("names", ("cat", "bool")), ("values", ("num",))],
                ("names",),
                [("agg", "agg"), ("top_n", "int"), ("shape", "text"), ("fmt", "fmt")],
            ),
        ),
        (
            "waterfall",
            _spec(
                "瀑布图：各分项对总量的增减贡献，支持下钻。",
                [("x", ("cat", "bool")), ("y", ("num",))],
                ("x",),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "pareto",
            _spec(
                "帕累托图：类目贡献 + 累计占比（二八分析），支持下钻。",
                [("x", ("cat", "bool")), ("y", ("num",))],
                ("x",),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "lollipop",
            _spec(
                "棒棒糖图：类目排名对比，比柱状图更轻量，支持下钻。",
                [("x", ("cat", "bool")), ("y", ("num",))],
                ("x", "y"),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "dumbbell",
            _spec(
                "哑铃图：同一批类目在两个数值指标 / 两个时期上的差异对比，支持下钻。",
                [
                    ("x", ("cat", "time", "bool")),
                    ("y1", ("num",)),
                    ("y2", ("num",)),
                ],
                ("x", "y1", "y2"),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "slope",
            _spec(
                "斜率图：比较同一批类目在两个时期之间的排名 / 数值变化，支持下钻。",
                [
                    ("x", ("cat", "bool")),
                    ("y", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("x", "y", "color"),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "bump",
            _spec(
                "凹凸图：比较多个分组在多个时期里的排名变化，支持下钻。",
                [
                    ("x", ("time", "cat")),
                    ("y", ("num",)),
                    ("group", ("cat", "bool")),
                ],
                ("x", "y", "group"),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "pictorial",
            _spec(
                "象形图：用图形符号重复次数比较类目数值，支持下钻。",
                [("x", ("cat", "bool")), ("y", ("num",))],
                ("x",),
                [("symbol", "text"), ("agg", "agg"), ("sort", "sort"),
                 ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "progress",
            _spec(
                "进度条列表：每类一条「名称 + 数值 + 进度」，适合完成度对比。",
                [("x", ("cat", "bool")), ("y", ("num",))],
                ("x", "y"),
                [("max", "float"), ("agg", "agg"), ("sort", "sort"),
                 ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "bullet",
            _spec(
                "子弹图：实际值 vs 目标值（目标列或 target_value 数值），支持下钻。",
                [
                    ("x", ("cat", "bool")),
                    ("actual", ("num",)),
                    ("target", ("num",)),
                ],
                ("x", "actual"),
                [("target", "target"), ("target_value", "float"), ("agg", "agg"),
                 ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "target",
            _spec(
                "目标图：实际值 vs 目标值，强调完成度，支持下钻。",
                [
                    ("x", ("cat", "bool")),
                    ("actual", ("num",)),
                    ("target", ("num",)),
                ],
                ("x", "actual"),
                [("target", "target"), ("target_value", "float"), ("agg", "agg"),
                 ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "kpi",
            _spec(
                "KPI 数字卡片：单个指标的总量/均值等，可带目标、环比 delta、迷你走势；"
                "在看板里可与其他图共用 link 联动。",
                [
                    ("value", ("num",)),
                    ("spark", ("num",)),
                    ("spark_x", ("time", "cat")),
                ],
                ("value",),
                [("agg", "agg"), ("label", "text"), ("fmt", "fmt"), ("delta", "target"),
                 ("delta_label", "text"), ("inverse", "bool"), ("target", "target"),
                 ("target_label", "text"), ("unit", "text"), ("prefix", "text"),
                 ("accent", "int"), ("metrics", "json"), ("expr", "text")],
            ),
        ),
        (
            "group_kpi",
            _spec(
                "KPI 卡片组：每个类目一张指标卡（names + values），一排看多个对象。",
                [("names", ("cat", "bool")), ("values", ("num",))],
                ("names",),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("unit", "text"),
                 ("delta", "target"), ("fmt", "fmt"), ("items", "json")],
            ),
        ),
        (
            "sparkline",
            _spec(
                "迷你走势：每个 group 一张无坐标轴小折线，最多 12 个，看多对象趋势。",
                [
                    ("x", ("time", "cat")),
                    ("y", ("num",)),
                    ("group", ("cat", "bool")),
                ],
                ("x", "y", "group"),
                [("agg", "agg"), ("fmt", "fmt")],
            ),
        ),
        (
            "trend",
            _spec(
                "趋势散点：x/y 都是数值列，散点加最小二乘回归线。",
                [
                    ("x", ("num",)),
                    ("y", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("x", "y"),
                [("agg", "agg"), ("fmt", "fmt")],
            ),
        ),
        (
            "quadrant",
            _spec(
                "四象限图：两个数值指标定位对象，颜色/大小再区分群体。",
                [
                    ("x", ("num",)),
                    ("y", ("num",)),
                    ("size", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("x", "y"),
                [("agg", "agg"), ("fmt", "fmt")],
            ),
        ),
        (
            "calendar",
            _spec(
                "日历热力图：按日期的数值强弱，适合看每日/周期性规律。",
                [("date", ("time",)), ("value", ("num",))],
                ("date",),
                [("agg", "agg"), ("fmt", "fmt")],
            ),
        ),
        (
            "gantt",
            _spec(
                "甘特图：任务的起止时间条，颜色区分负责人/状态。",
                [
                    ("task", ("cat", "bool")),
                    ("start", ("time", "cat")),
                    ("end", ("time", "cat")),
                    ("color", ("cat", "bool")),
                ],
                ("task", "start", "end"),
                [("fmt", "fmt")],
            ),
        ),
        (
            "candlestick",
            _spec(
                "K 线图：开高低收随日期的走势对比。",
                [
                    ("date", ("time",)),
                    ("open", ("num",)),
                    ("high", ("num",)),
                    ("low", ("num",)),
                    ("close", ("num",)),
                ],
                ("date", "open", "high", "low", "close"),
                [("fmt", "fmt")],
            ),
        ),
        (
            "sankey",
            _spec(
                "桑基图：流量在「来源 → 去向」之间的流转与大小；两级用 source/target，"
                "多级用 path。",
                [
                    ("source", ("cat", "bool")),
                    ("target", ("cat", "bool")),
                    ("value", ("num",)),
                ],
                ("value",),
                [("path", ("strlist", "cat")), ("agg", "agg"), ("fmt", "fmt")],
            ),
        ),
        (
            "graph",
            _spec(
                "关系图：节点之间的连接与权重（source → target）。",
                [
                    ("source", ("cat", "bool")),
                    ("target", ("cat", "bool")),
                    ("value", ("num",)),
                ],
                ("source", "target"),
                [("agg", "agg"), ("fmt", "fmt")],
            ),
        ),
        (
            "map_flow",
            _spec(
                "地图流向图：省份之间的流量/迁徙对比（source/target 为省份）。",
                [
                    ("source", ("cat", "bool")),
                    ("target", ("cat", "bool")),
                    ("value", ("num",)),
                ],
                ("source", "target"),
                [("agg", "agg"), ("map", "text"), ("fmt", "fmt")],
            ),
        ),
        (
            "geo_map",
            _spec(
                "地图：按省份/区域的数值填色对比；drill 可下钻到更细一级区域。",
                [("region", ("cat", "bool")), ("value", ("num",))],
                ("region",),
                [("agg", "agg"), ("map", "text"), ("drill", "drill"), ("fmt", "fmt")],
            ),
        ),
        (
            "map_bubble",
            _spec(
                "地图气泡：区域数值用气泡大小/颜色对比，可下钻。",
                [
                    ("region", ("cat", "bool")),
                    ("value", ("num",)),
                    ("size", ("num",)),
                    ("color", ("cat", "bool")),
                ],
                ("region",),
                [("agg", "agg"), ("map", "text"), ("drill", "drill"), ("fmt", "fmt")],
            ),
        ),
        (
            "theme_river",
            _spec(
                "主题河流图：多个类别随时间的占比/量级变化。",
                [
                    ("x", ("time", "cat")),
                    ("color", ("cat", "bool")),
                    ("value", ("num",)),
                ],
                ("x", "color"),
                [("agg", "agg"), ("sort", "sort"), ("top_n", "int"), ("fmt", "fmt")],
            ),
        ),
        (
            "table",
            _spec(
                "表格：明细表（columns）或按 groupby 汇总后的汇总表，适合字段多、"
                "无法用单图表达时。groupby 写成 "
                '{"columns":["维度列"],"value":"数值列","agg":"sum"}；'
                "明细表不要同时传 groupby。",
                [],
                (),
                [("columns", ("strlist", "any")), ("groupby", "json"),
                 ("limit", "int"), ("total", "bool"), ("index", "bool"),
                 ("bar", "text"), ("stripe", "bool"), ("fmt", "fmt")],
            ),
        ),
    ]
)

# 模型偶尔会返回中文图表名：别名 -> 图表名，或 (图表名, 强制参数)
_CHART_ALIASES: Dict[str, Any] = {
    "柱状图": "bar",
    "条形图": "bar",
    "柱形图": "bar",
    "百分比柱状图": "bar_pct",
    "百分比堆叠柱": "bar_pct",
    "折线图": "line",
    "曲线图": "line",
    "面积图": "area",
    "百分比面积图": "area_pct",
    "组合图": "combo",
    "柱线图": "combo",
    "散点图": "scatter",
    "气泡图": ("scatter", {}),
    "直方图": "histogram",
    "分布图": "histogram",
    "箱线图": "box",
    "箱型图": "box",
    "热力图": "heatmap",
    "相关矩阵": "matrix",
    "相关系数矩阵": "matrix",
    "雷达图": "radar",
    "平行坐标": "parallel",
    "饼图": "pie",
    "环图": "pie",
    "环形图": ("pie", {"donut": True}),
    "甜甜圈图": ("pie", {"donut": True}),
    "玫瑰图": "rose",
    "南丁格尔图": "rose",
    "漏斗图": "funnel",
    "金字塔图": "pyramid",
    "矩形树图": "treemap",
    "树图": "treemap",
    "旭日图": "sunburst",
    "层级图": "tree",
    "瓦片图": "tile",
    "词云": "wordcloud",
    "词云图": "wordcloud",
    "瀑布图": "waterfall",
    "帕累托图": "pareto",
    "二八图": "pareto",
    "棒棒糖图": "lollipop",
    "哑铃图": "dumbbell",
    "斜率图": "slope",
    "凹凸图": "bump",
    "象形图": "pictorial",
    "进度条": "progress",
    "进度图": "progress",
    "子弹图": "bullet",
    "目标图": "target",
    "kpi卡片": "kpi",
    "kpi": "kpi",
    "指标卡": "kpi",
    "指标卡片": "kpi",
    "kpi卡片组": "group_kpi",
    "指标卡组": "group_kpi",
    "迷你走势": "sparkline",
    "迷你图": "sparkline",
    "趋势图": "trend",
    "四象限图": "quadrant",
    "象限图": "quadrant",
    "日历图": "calendar",
    "日历热力图": "calendar",
    "甘特图": "gantt",
    "k线图": "candlestick",
    "K线图": "candlestick",
    "蜡烛图": "candlestick",
    "桑基图": "sankey",
    "关系图": "graph",
    "网络图": "graph",
    "地图": "geo_map",
    "中国地图": "geo_map",
    "地图气泡": "map_bubble",
    "地图流向": "map_flow",
    "迁徙图": "map_flow",
    "主题河流图": "theme_river",
    "河流图": "theme_river",
    "明细表": "table",
    "表格": "table",
    "数据表": "table",
}

_CHART_FUNCS: Dict[str, Any] = {}
for _name in _CHARTS:
    _fn = (
        getattr(_chart_mod, _name, None)
        or getattr(_extra_mod, _name, None)
        or getattr(_maps_mod, _name, None)
    )
    if _fn is not None:
        _CHART_FUNCS[_name] = _fn
if "table" not in _CHART_FUNCS:
    _CHART_FUNCS["table"] = _extra_mod.table

_SIGNATURES: Dict[str, inspect.Signature] = {}


def _signature(chart: str) -> Optional[inspect.Signature]:
    sig = _SIGNATURES.get(chart)
    if sig is None and chart in _CHART_FUNCS:
        try:
            sig = inspect.signature(_CHART_FUNCS[chart])
        except (TypeError, ValueError):
            return None
        _SIGNATURES[chart] = sig
    return sig


def _accepts(chart: str, key: str) -> bool:
    """图表函数是否接受某个关键字参数（带 **kwargs 的视为接受）。"""
    sig = _signature(chart)
    if sig is None:
        return False
    if key in sig.parameters:
        return True
    return any(p.kind is inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())


def _catalog_text() -> str:
    """把白名单渲染成给大模型看的紧凑清单。"""
    lines: List[str] = []
    for name, spec in _CHARTS.items():
        req = set(spec["required"])
        parts = []
        for key, kinds in spec["columns"].items():
            label = "、".join(_KIND_LABEL[k] for k in kinds)
            mark = "*" if key in req else ""
            parts.append("%s%s(%s)" % (key, mark, label))
        extras = []
        for key, kind in spec["options"].items():
            if isinstance(kind, tuple):
                extras.append("%s(列表)" % key)
            else:
                extras.append(key)
        line = "- %s：%s" % (name, spec["summary"])
        if parts:
            line += "\n  列参数：" + "，".join(parts)
        if extras:
            line += "\n  其他参数：" + "、".join(extras)
        lines.append(line)
    lines.append(
        "- 说明：`*` 表示必填列；num 数值、time 时间、cat 类别、bool 布尔。"
        "`drill` 是下钻层级列（从粗到细，如 [\"大区\",\"省份\"]）；"
        "`link` 是联动键，同一个看板里 link 相同的图表会一起筛选。"
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 数据说明（datadesc）
# ---------------------------------------------------------------------------
def _pandas_profile(df) -> str:
    """datadesc 不可用或数据太怪时的兜底描述。"""
    lines = [
        "# 数据集结构",
        "",
        "- 规模: %d 行 × %d 列" % (len(df), len(df.columns)),
        "",
        "## 字段总览",
        "",
        "| 字段 | 类型 | 空值 | 唯一 | 示例 |",
        "|---|---|---|---|---|",
    ]
    for col in df.columns[:60]:
        s = df[col]
        try:
            kind = column_kind(s)
        except Exception:
            kind = "cat"
        example = ""
        try:
            non_null = s.dropna()
            if len(non_null):
                example = str(non_null.iloc[0])[:40].replace("|", "\\|")
        except Exception:
            pass
        lines.append(
            "| `%s` | %s | %d | %d | `%s` |"
            % (
                col,
                _KIND_LABEL.get(kind, kind),
                int(s.isna().sum()),
                int(s.nunique(dropna=True)),
                example,
            )
        )
    return "\n".join(lines)


def _kind_section(df) -> str:
    lines = ["", "## 列类型（pandas）", "", "| 列 | 类型 | 唯一值 |", "|---|---|---|"]
    for col in df.columns[:60]:
        try:
            kind = column_kind(df[col])
        except Exception:
            kind = "cat"
        try:
            n = int(df[col].nunique(dropna=True))
        except Exception:
            n = -1
        lines.append("| `%s` | %s | %d |" % (col, _KIND_LABEL.get(kind, kind), n))
    return "\n".join(lines)


def describe_dataframe(
    df,
    *,
    max_rows: int = 20000,
    max_chars: int = 9000,
    include_prompt: bool = False,
) -> str:
    """用 datadesc 把 DataFrame 变成一段给大模型看的中文数据说明。

    参数
    ----
    df : DataFrame 或可被 ``ensure_frame`` 接受的数据
    max_rows : int
        最多分析多少行（只影响描述，不影响后面画图）。
    max_chars : int
        描述的最大字符数，超出截断。
    include_prompt : bool
        默认 False：去掉 datadesc 末尾那段“给 AI 的生成提示”（对选图无用，且很长）。
    """
    frame = ensure_frame(df)
    if frame is None or getattr(frame, "empty", False) or frame.shape[1] == 0:
        return _pandas_profile(frame) if frame is not None else "# 数据集结构\n\n（空数据）"

    sample = frame.head(max(1, int(max_rows)))
    options = _dd.Options(
        max_rows=max_rows,
        sample_cap=min(3000, max(1, len(sample))),
        preview=0,
        compact=True,
    )
    path = None
    try:
        fd, path = tempfile.mkstemp(prefix="edv_suggest_", suffix=".csv")
        os.close(fd)
        sample.to_csv(path, index=False, encoding="utf-8")
        records, meta, columns = _dd.load_any(path, options)
        bundle = _dd.build_spec(records, meta, options, columns)
        text = _dd.render_markdown(bundle, options)
        text = re.sub(r"^# 数据描述 · .*$", "# 数据集结构", text, count=1, flags=re.M)
        text = re.sub(r"^- 生成: .*$", "", text, count=1, flags=re.M)
        text = re.sub(
            r"^- 来源: `[^`]*`", "- 来源: 当前 DataFrame", text, count=1, flags=re.M
        )
        text = re.sub(r"`?\$\[\"([^\"]+)\"\]`?", r"`\1`", text)
        text = re.sub(r"\$\[\"([^\"]+)\"\]", r"\1", text)
        if not include_prompt:
            text = text.split("## 给 AI 的生成提示", 1)[0].rstrip()
        text = re.sub(r"\n{3,}", "\n\n", text).rstrip()
    except Exception:
        text = _pandas_profile(sample)
    finally:
        if path and os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass

    text += "\n" + _kind_section(sample)
    if len(text) > max_chars:
        text = text[:max_chars].rstrip() + "\n…（描述已截断）"
    return text


# ---------------------------------------------------------------------------
# 大模型调用
# ---------------------------------------------------------------------------
def _post_json(url: str, payload: Mapping[str, Any], key: str, timeout: float) -> str:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + key,
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", "replace")
    try:
        obj = json.loads(body)
    except ValueError:
        raise LLMError("大模型返回的不是 JSON：%s" % body[:300])
    if isinstance(obj, dict) and obj.get("error"):
        err = obj["error"]
        msg = err.get("message") if isinstance(err, dict) else str(err)
        raise LLMError("大模型返回错误：%s" % (msg or err))
    try:
        return obj["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise LLMError("大模型返回结构异常：%s" % body[:300])


def _chat_completion(
    messages: Sequence[Mapping[str, str]],
    config: LLMConfig,
    *,
    json_mode: bool = True,
) -> str:
    """调用 OpenAI 兼容的 chat/completions，返回 message.content。"""
    payload: Dict[str, Any] = {
        "model": config.model,
        "messages": list(messages),
        "temperature": config.temperature,
        "stream": False,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    url = config.endpoint()
    try:
        return _post_json(url, payload, config.api_key or "", config.timeout)
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", "replace")
        except Exception:
            pass
        # 有些兼容服务不支持 response_format：去掉后重试一次
        if json_mode and exc.code in (400, 422):
            payload.pop("response_format", None)
            try:
                return _post_json(url, payload, config.api_key or "", config.timeout)
            except urllib.error.HTTPError as exc2:
                try:
                    body = exc2.read().decode("utf-8", "replace")
                except Exception:
                    pass
                raise LLMError(
                    "大模型接口失败（HTTP %s）：%s" % (exc2.code, body[:400])
                )
        raise LLMError("大模型接口失败（HTTP %s）：%s" % (exc.code, body[:400]))
    except urllib.error.URLError as exc:
        raise LLMError("连不上大模型接口 %s：%s" % (url, exc.reason))
    except TimeoutError:
        raise LLMError("调用大模型超时（%.0fs）" % config.timeout)


_SYSTEM_PROMPT = (
    "你是一位资深数据分析师和图表顾问。"
    "你的任务是：只输出一个 JSON 对象，为数据挑选最合适的对比图表；"
    "必要时输出多张图组成看板（例如 KPI 卡片 + 明细图，用 link 联动）。"
    "不要输出 Markdown 代码块、解释、前后缀，只能输出 JSON。"
)


def _user_prompt(aspect: str, description: str) -> str:
    return """## 用户想分析的方向
%s

## 数据说明
%s

## 可用图表（chart 只能取下列之一）
%s

## 输出格式
严格输出一个 JSON 对象。单图：
{
  "chart": "bar",
  "params": {"x": "列名", "y": "列名", "color": "列名", "agg": "sum"},
  "title": "不超过 20 个字的标题",
  "reason": "一句话说明为什么选这个图"
}
多图看板（1~%d 张图，联动时用同一 link）：
{
  "title": "看板标题",
  "desc": "可选的一句话说明",
  "cols": 2,
  "charts": [
    {"chart": "kpi", "params": {"value": "销售额", "label": "总销售额", "link": "g1"}},
    {"chart": "bar", "params": {"x": "大区", "y": "销售额", "agg": "sum",
                                "drill": ["大区", "省份"], "link": "g1"}}
  ],
  "reason": "一句话说明"
}

## 规则
1. 只能使用数据说明里真实存在的列名，严禁编造列名。
2. y / value / actual / bar / line / size 必须是数值列；
   x / color / group / names / region / source / target / path 必须是类别或时间列。
3. params 只放确实需要的参数，不要输出 null；不要输出 theme、height、colors 等样式参数。
4. agg 只能取：%s；fmt 只能取：%s。
5. 想对比“总量/均值”且只有一两个指标时，优先用 kpi 或 group_kpi；
   想同时看指标头和明细、且需要点击联动时，用多图 + 相同 link。
6. 数据里有多级类别（如大区→省份→城市）且用户想逐级看时，给 x 并加
   drill：从粗到细的层级列列表；只有图表支持 drill 时才加。
7. 选图原则：类目大小用 bar，结构占比用 bar_pct / pie，时间趋势用 line / area，
   两期变化用 slope / dumbbell，排名变化用 bump，两个指标同时对比用 combo，
   目标完成度用 bullet / target，多指标综合对比用 radar，交叉对比用 heatmap，
   分布用 histogram / box，流量流转用 sankey，多层级构成用 treemap / sunburst。
8. 标题用中文，简洁；如果数据里没有合适列，chart 用 "bar"。
""" % (
        aspect.strip(),
        description.strip(),
        _catalog_text(),
        MAX_CHARTS,
        "、".join(AGGS),
        "、".join(FORMATS),
    )


def _parse_json_object(text: str) -> Dict[str, Any]:
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw).strip()
    try:
        obj = json.loads(raw)
    except ValueError:
        start, end = raw.find("{"), raw.rfind("}")
        if start < 0 or end <= start:
            raise LLMError("大模型没有返回 JSON：%s" % raw[:300])
        try:
            obj = json.loads(raw[start : end + 1])
        except ValueError:
            raise LLMError("大模型返回的 JSON 无法解析：%s" % raw[:300])
    if not isinstance(obj, dict):
        raise LLMError("大模型返回的 JSON 不是对象：%s" % raw[:300])
    return obj


def _request_plan(aspect: str, description: str, config: LLMConfig) -> Dict[str, Any]:
    messages = [
        {"role": "system", "content": _SYSTEM_PROMPT},
        {"role": "user", "content": _user_prompt(aspect, description)},
    ]
    raw = _chat_completion(messages, config)
    try:
        return _parse_json_object(raw)
    except LLMError:
        # 给模型一次纠错机会，避免偶发的多余文字直接失败
        messages = messages + [
            {"role": "assistant", "content": (raw or "")[:1500]},
            {"role": "user", "content": "上一条不是合法 JSON。请只输出一个 JSON 对象，不要任何其他文字。"},
        ]
        raw = _chat_completion(messages, config)
        return _parse_json_object(raw)


# ---------------------------------------------------------------------------
# 计划校验 / 补全
# ---------------------------------------------------------------------------
def _match_column(df, name: Any) -> Optional[str]:
    if name is None:
        return None
    if not isinstance(name, str):
        name = str(name)
    name = name.strip().strip("`")
    if name in df.columns:
        return name
    for col in df.columns:
        if str(col) == name:
            return col
    return None


def _pick_column(df, kinds: Iterable[str], used: Iterable[Any] = ()) -> Optional[str]:
    used_set = set(used)
    for col in df.columns:
        if col in used_set:
            continue
        try:
            kind = column_kind(df[col])
        except Exception:
            continue
        if kind in kinds:
            return col
    return None


def _truthy(value: Any) -> bool:
    if isinstance(value, str):
        return value.strip().lower() in ("1", "true", "yes", "y", "是", "开")
    return bool(value)


def _clean_option(df, key: str, value: Any, kind: Any, warnings: List[str]) -> Any:
    """清洗一个非列参数；返回 _UNSET 表示丢弃。"""
    if kind == "agg":
        val = str(value).strip().lower()
        if val in AGGS:
            return val
        warnings.append("聚合方式 `%s` 不支持，已忽略。" % value)
        return _UNSET
    if kind == "fmt":
        if value in FORMATS:
            return value
        return _UNSET
    if kind == "sort":
        val = str(value).strip()
        if val in ("desc", "asc", "none"):
            return val
        col = _match_column(df, val)
        return col if col is not None else _UNSET
    if kind == "bool":
        return _truthy(value)
    if kind == "int":
        try:
            n = int(value)
        except (TypeError, ValueError):
            return _UNSET
        if key in ("top_n", "limit"):
            return max(1, min(500, n))
        if key == "bins":
            return max(1, min(200, n))
        if key == "max_cols":
            return max(2, min(30, n))
        if key == "accent":
            return max(0, min(8, n))
        return n
    if kind == "float":
        try:
            return float(value)
        except (TypeError, ValueError):
            return _UNSET
    if kind == "text":
        text = str(value).strip()
        return text[:80] if text else _UNSET
    if kind == "target":
        # 可以是数值列名，也可以是字面数值
        col = _match_column(df, value)
        if col is not None:
            try:
                if column_kind(df[col]) == "num":
                    return col
            except Exception:
                pass
        try:
            return float(value)
        except (TypeError, ValueError):
            return _UNSET
    if kind == "json":
        if isinstance(value, (dict, list)):
            return value
        return _UNSET
    if isinstance(kind, tuple) and kind[0] in ("strlist", "drill"):
        want = kind[1] if len(kind) > 1 else "any"
        values = value if isinstance(value, (list, tuple)) else [value]
        cols: List[str] = []
        for item in values:
            col = _match_column(df, item)
            if col is None:
                warnings.append("层级/列表列 `%s` 不存在，已跳过。" % item)
                continue
            if want != "any":
                try:
                    got = column_kind(df[col])
                except Exception:
                    got = None
                if got != want:
                    warnings.append("列 `%s` 的类型不适合放进列表，已跳过。" % col)
                    continue
            if col not in cols:
                cols.append(col)
        return cols or _UNSET
    return _UNSET


_UNSET = object()


# 可选数值参数：模型给了但列不可用时，尽量换一个数值列
_NUMERIC_OPTIONAL = ("y", "y1", "y2", "value", "actual", "values", "bar", "line", "size")
# 同一列允许出现的“重复角色”（长表结构很常见）
_DUP_OK = {
    "value": {"values", "y", "bar", "line", "actual", "size", "y1", "y2"},
    "names": {"x", "color", "group"},
}


def _normalise_one(
    df, aspect: str, entry: Mapping[str, Any], *, single: bool = True
) -> Tuple[str, "OrderedDict[str, Any]", List[str]]:
    warnings: List[str] = []
    raw_chart = str(entry.get("chart") or "").strip()
    alias = _CHART_ALIASES.get(raw_chart, raw_chart.lower())
    forced: Dict[str, Any] = {}
    if isinstance(alias, tuple):
        chart, forced = alias[0], dict(alias[1])
    else:
        chart = alias
    if chart not in _CHARTS:
        warnings.append("模型选择的图表 `%s` 不在支持范围，已改用柱状图。" % raw_chart)
        chart = "bar"
    spec = _CHARTS[chart]

    raw_params = entry.get("params")
    if not isinstance(raw_params, Mapping):
        # 也兼容把参数直接放在顶层的返回
        raw_params = {
            k: v
            for k, v in entry.items()
            if k in spec["columns"] or k in spec["options"]
            or k in ("drill", "link", "title", "subtitle")
        }
    else:
        raw_params = dict(raw_params)
    for key, value in forced.items():
        raw_params.setdefault(key, value)

    # 标题/副标题既允许放 params，也允许放顶层
    if not raw_params.get("title") and entry.get("title"):
        raw_params["title"] = entry.get("title")
    if not raw_params.get("subtitle") and entry.get("subtitle"):
        raw_params["subtitle"] = entry.get("subtitle")

    params: "OrderedDict[str, Any]" = OrderedDict()
    drill_value = None
    link_value = None
    for key, value in raw_params.items():
        if value is None:
            continue
        if key == "drill":
            if not _accepts(chart, "drill"):
                warnings.append("图表 `%s` 不支持下钻，已忽略 drill。" % chart)
                continue
            drill_value = _clean_option(df, "drill", value, ("drill", "cat"), warnings)
            if drill_value is _UNSET:
                drill_value = None
        elif key == "link":
            if not _accepts(chart, "link"):
                warnings.append("图表 `%s` 不支持联动，已忽略 link。" % chart)
                continue
            link_value = str(value).strip()[:40] if not isinstance(value, (dict, list)) else value
        elif key in spec["options"] and isinstance(spec["options"][key], tuple):
            # path / dims / columns / groupby 这类“列名列表”参数
            cleaned = _clean_option(df, key, value, spec["options"][key], warnings)
            if cleaned is not _UNSET:
                params[key] = cleaned
        elif key in spec["columns"]:
            col = _match_column(df, value)
            if col is None:
                warnings.append("模型给的列 `%s` 不存在，已忽略。" % value)
                continue
            params[key] = col
        elif key in spec["options"]:
            cleaned = _clean_option(
                df, key, value, spec["options"][key], warnings
            )
            if cleaned is not _UNSET:
                params[key] = cleaned
        elif key in ("title", "subtitle"):
            text = str(value).strip()
            if text:
                params[key] = text[:80]

    # 检查列类型 / 去重
    resolved: "OrderedDict[str, Any]" = OrderedDict()
    for key, kinds in spec["columns"].items():
        value = params.get(key)
        if value is None:
            continue
        if isinstance(value, (list, tuple)):
            # path 的多级列表由 options 通道处理
            continue
        try:
            kind = column_kind(df[value])
        except Exception:
            kind = None
        if kind not in kinds:
            warnings.append("列 `%s` 的类型不适合作为 %s，已忽略。" % (value, key))
            continue
        if value in resolved.values():
            allowed = _DUP_OK.get(key, set()) & set(k for k, v in resolved.items() if v == value)
            if not allowed:
                warnings.append("列 `%s` 被重复使用，已忽略 %s。" % (value, key))
                continue
        resolved[key] = value

    # 补必填
    for key in spec["required"]:
        if key in resolved:
            continue
        if key == "path" and params.get("path"):
            resolved["path"] = params["path"]
            continue
        if key == "names" and chart == "group_kpi" and params.get("items"):
            continue
        if key in spec["options"]:
            continue
        kinds = spec["columns"].get(key)
        if kinds is None:
            continue
        pick = _pick_column(df, kinds, used=resolved.values())
        if pick is None:
            raise _CannotBuild("数据里没有适合作为 %s 的列" % key)
        resolved[key] = pick
        warnings.append("模型没给 %s，已自动选择列 `%s`。" % (key, pick))

    # 平行坐标：模型没给 dims 时自动挑几个数值列
    if "dims" in spec["required"] and not params.get("dims"):
        picks = [c for c in df.columns if column_kind(df[c]) == "num"][:4]
        if len(picks) < 1:
            raise _CannotBuild("数据里没有足够的数值列做平行坐标")
        params["dims"] = picks
        warnings.append("模型没给 dims，已自动选择 %d 个数值列。" % len(picks))

    # 模型给了 y 但列名/类型不对时，尽量补一个数值列，避免退化成计数
    for key in _NUMERIC_OPTIONAL:
        if key not in spec["columns"] or key in resolved or key not in raw_params:
            continue
        if key in spec["required"]:
            continue
        pick = _pick_column(df, spec["columns"][key], used=resolved.values())
        if pick is not None:
            resolved[key] = pick
            warnings.append("模型给的 %s 不可用，已自动选择列 `%s`。" % (key, pick))

    # sankey 的 source/target 与 path 二选一
    if chart == "sankey":
        has_path = params.get("path") or drill_value
        if has_path:
            if params.get("path"):
                resolved["path"] = params["path"]
        else:
            for key in ("source", "target"):
                if key not in resolved:
                    pick = _pick_column(df, ("cat", "bool"), used=resolved.values())
                    if pick is not None:
                        resolved[key] = pick
                        warnings.append("桑基图缺少 %s，已自动选择列 `%s`。" % (key, pick))
    if chart == "treemap" or chart == "sunburst" or chart == "tree":
        if "path" not in resolved:
            # 允许模型把 path 拆成 x/names 之类
            fallback_path = None
            for key in ("x", "names", "group", "color"):
                col = resolved.get(key) or _match_column(df, raw_params.get(key))
                if col is not None and col not in (fallback_path or []):
                    fallback_path = col
            if fallback_path:
                resolved["path"] = fallback_path
            else:
                raise _CannotBuild("层级图需要至少一个类别列作为 path")

    if chart in ("bullet", "target"):
        if "target" not in resolved and "target_value" not in params:
            raise _CannotBuild("子弹图/目标图需要目标列或目标数值")

    if chart == "table":
        cols = params.get("columns")
        if isinstance(cols, str):
            cols = [cols]
        gb = params.get("groupby")
        if isinstance(gb, str):
            gb = [gb]

        def _numeric_col() -> Optional[str]:
            for c in (cols or []):
                if c in df and column_kind(df[c]) == "num":
                    return c
            return _pick_column(df, ("num",))

        if isinstance(gb, dict):
            # 支持两种写法：
            #   框架原生 {"columns": ["大区"], "value": "销售额", "agg": "sum"}
            #   模型常见的 {"大区": "sum"} / {"大区": "销售额"}
            value = gb.get("value")
            vcol = _match_column(df, value) if value else None
            agg = gb.get("agg")
            dims = gb.get("columns") or gb.get("by") or gb.get("dims")
            dims_list: List[str] = []
            if dims is None:
                for k, v in gb.items():
                    if str(k).lower() in ("value", "agg", "columns", "by", "dims"):
                        continue
                    c = _match_column(df, k)
                    if c is None:
                        continue
                    dims_list.append(c)
                    if isinstance(v, str) and v.lower() in AGGS:
                        agg = agg or v
                    elif isinstance(v, str):
                        vc = _match_column(df, v)
                        if vc is not None and column_kind(df[vc]) == "num":
                            vcol = vcol or vc
            else:
                ds = dims if isinstance(dims, (list, tuple)) else [dims]
                dims_list = [c for c in (_match_column(df, d) for d in ds if d) if c]
            # 维度列去重且保持顺序
            dims_list = list(dict.fromkeys(dims_list))
            if vcol is None:
                vcol = _numeric_col()
            if dims_list:
                clean_gb = {"columns": dims_list[:4]}
                if vcol:
                    clean_gb["value"] = vcol
                    clean_gb["agg"] = agg if agg in AGGS else "sum"
                else:
                    clean_gb["agg"] = "count"
                gb = clean_gb
            else:
                # 没解析出分组维度：退回明细表，别让 table 报错
                warnings.append("表格的 groupby 没解析出分组列，已改为明细表。")
                gb = None
        elif isinstance(gb, (list, tuple)):
            dims_list = [c for c in (_match_column(df, d) for d in gb if d) if c]
            dims_list = list(dict.fromkeys(dims_list))
            if dims_list:
                vcol = _numeric_col()
                gb = {"columns": dims_list[:4]}
                if vcol:
                    gb["value"] = vcol
                    gb["agg"] = "sum"
                else:
                    gb["agg"] = "count"
            else:
                gb = None
        if gb:
            params["groupby"] = gb
            if cols:
                warnings.append(
                    "表格同时给了 columns 和 groupby，已按汇总表生成（value=%s）。"
                    % (gb.get("value") or "count")
                )
                params.pop("columns", None)
        bar = params.get("bar")
        if isinstance(bar, str) and bar.strip().lower() in ("true", "yes", "1"):
            params["bar"] = True

    # 统一按白名单顺序输出：列参数 -> 其他参数 -> drill/link -> 标题
    ordered: "OrderedDict[str, Any]" = OrderedDict()
    for key in spec["columns"]:
        if key in resolved:
            ordered[key] = resolved[key]
    for key in spec["options"]:
        if key in params and key not in ordered:
            ordered[key] = params[key]
    if drill_value:
        ordered["drill"] = drill_value
    if link_value:
        ordered["link"] = link_value

    title = params.get("title") or ""
    subtitle = params.get("subtitle") or ""
    if not title and single:
        short = re.sub(r"\s+", " ", aspect).strip()
        title = (short[:22] + "…") if len(short) > 23 else short
    if title:
        ordered["title"] = str(title)[:60]
    if subtitle:
        ordered["subtitle"] = str(subtitle)[:80]

    return chart, ordered, warnings


def _normalise_plan(
    df, aspect: str, plan: Mapping[str, Any]
) -> Tuple[List[Tuple[str, "OrderedDict[str, Any]"]], str, str, int, List[str]]:
    """把模型返回的单图或多图计划规范化。

    返回 (charts, title, desc, cols, warnings)，charts 为 [(chart, params), ...]。
    """
    warnings: List[str] = []
    entries: List[Mapping[str, Any]] = []
    raw_charts = plan.get("charts")
    if isinstance(raw_charts, list):
        entries = [e for e in raw_charts if isinstance(e, Mapping)]
    elif plan.get("chart"):
        entries = [plan]
    if not entries:
        raise _CannotBuild("模型没有给出 chart")

    single = len(entries) == 1
    if len(entries) > MAX_CHARTS:
        warnings.append("模型给了太多图表，只保留前 %d 张。" % MAX_CHARTS)
        entries = entries[:MAX_CHARTS]

    charts: List[Tuple[str, "OrderedDict[str, Any]"]] = []
    for entry in entries:
        try:
            chart, params, w = _normalise_one(df, aspect, entry, single=single)
        except _CannotBuild as exc:
            warnings.append("图表 `%s` 不可用（%s），已跳过。" % (entry.get("chart"), exc))
            continue
        warnings.extend(w)
        charts.append((chart, params))

    if not charts:
        raise _CannotBuild("模型给出的图表都不可用")

    # 联动键统一：只要有一张图设置了 link，同组其它支持 link 的图自动补齐
    links = [p.get("link") for _, p in charts if p.get("link")]
    if links and len(charts) > 1:
        link = links[0]
        for chart, params in charts:
            if not params.get("link") and _accepts(chart, "link"):
                params["link"] = link
                warnings.append("图表 `%s` 已自动加入联动组 `%s`。" % (chart, link))

    title = str(plan.get("title") or "").strip()
    desc = str(plan.get("desc") or plan.get("description") or "").strip()
    try:
        cols = int(plan.get("cols") or 2)
    except (TypeError, ValueError):
        cols = 2
    cols = max(1, min(4, cols))
    if not title and len(charts) > 1:
        short = re.sub(r"\s+", " ", aspect).strip()
        title = (short[:26] + "…") if len(short) > 27 else short
    return charts, title, desc[:200], cols, warnings


def _fallback_plan(
    df, aspect: str
) -> Tuple[List[Tuple[str, "OrderedDict[str, Any]"]], str, str, int, List[str]]:
    warnings = ["已退回安全图表。"]
    cat = _pick_column(df, ("cat", "bool"))
    num = _pick_column(df, ("num",))
    if cat is not None:
        params: "OrderedDict[str, Any]" = OrderedDict([("x", cat)])
        if num is not None:
            params["y"] = num
        title = re.sub(r"\s+", " ", aspect).strip()
        params["title"] = (title[:22] + "…") if len(title) > 23 else title
        return [("bar", params)], "", "", 2, warnings
    warnings.append("数据里没有类别列，已改为明细表。")
    return [("table", OrderedDict([("limit", 100)]))], "", "", 2, warnings


def _build_chart(df, chart: str, kwargs: Mapping[str, Any]) -> Chart:
    func = _CHART_FUNCS.get(chart)
    if func is None:
        raise _CannotBuild("未实现的图表：%s" % chart)
    # theme 只在函数签名支持时传，避免 table 之类的函数报错
    call_kwargs = dict(kwargs)
    if "theme" in call_kwargs and "theme" not in inspect.signature(func).parameters:
        call_kwargs.pop("theme")
    return func(df, **call_kwargs)


# ---------------------------------------------------------------------------
# 源码生成
# ---------------------------------------------------------------------------
def _format_value(value: Any) -> str:
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, bool):
        return "True" if value else "False"
    if value is None:
        return "None"
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_format_value(v) for v in value) + "]"
    if isinstance(value, dict):
        items = ", ".join(
            "%s: %s" % (_format_value(str(k)), _format_value(v)) for k, v in value.items()
        )
        return "{" + items + "}"
    if isinstance(value, float):
        return repr(value)
    return repr(value)


def _call_source(
    chart: str, kwargs: Mapping[str, Any], var_name: str, target: str
) -> str:
    args = [var_name] + ["%s=%s" % (k, _format_value(v)) for k, v in kwargs.items()]
    single = "%s = edv.%s(%s)" % (target, chart, ", ".join(args))
    if len(single) <= 88:
        return single
    body = "\n".join("    %s," % arg for arg in args)
    return "%s = edv.%s(\n%s\n)" % (target, chart, body)


def _format_source(
    charts: Sequence[Tuple[str, Mapping[str, Any]]],
    var_name: str = "df",
    palette: Optional[str] = None,
    title: str = "",
    desc: str = "",
    cols: int = 2,
) -> str:
    lines = [
        "import eazy_data_viz as edv",
        "",
        "# %s 换成你自己的 DataFrame 变量名即可" % var_name,
    ]
    used: Dict[str, int] = {}
    names: List[str] = []
    for chart, kwargs in charts:
        name = chart
        if name in used:
            used[name] += 1
            name = "%s_%d" % (chart, used[name])
        else:
            used[name] = 1
        names.append(name)
        lines.append(_call_source(chart, kwargs, var_name, name))
    if len(charts) == 1:
        if palette:
            lines.append("%s.palette(%s)" % (names[0], _format_value(palette)))
        lines.append("%s.show()" % names[0])
    else:
        opts = ["cols=%d" % cols]
        if title:
            opts.append("title=%s" % _format_value(title))
        if desc:
            opts.append("desc=%s" % _format_value(desc))
        if palette:
            opts.append("palette=%s" % _format_value(palette))
        lines.append("")
        lines.append("edv.show(%s)" % ", ".join(names + opts))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# 对外结果对象
# ---------------------------------------------------------------------------
@dataclass
class Suggestion:
    """``suggest`` 的返回值：图表（可多张）+ 源码 + 可解释信息。"""

    charts: List[Chart]
    code: str
    plan: Dict[str, Any]
    description: str
    aspect: str = ""
    reason: str = ""
    warnings: List[str] = field(default_factory=list)
    title: str = ""
    desc: str = ""
    cols: int = 2

    @property
    def chart(self) -> Chart:
        """第一张图（兼容单图用法）。"""
        return self.charts[0]

    @property
    def chart_type(self) -> str:
        name = self.plan.get("chart")
        if not name:
            entries = self.plan.get("charts") or []
            name = entries[0].get("chart") if entries else ""
        return str(name or "")

    def show(self, *, show_code: bool = True, show_reason: bool = True) -> "Suggestion":
        """显示图表；在图表下面附上可直接复制的 Python 源码。

        * Streamlit 中：看板 + 推荐理由 + ``st.code``（自带复制按钮）；
        * 其他环境：打印源码，再打开图表。
        """
        from .render import is_streamlit

        if is_streamlit():
            import streamlit as st

            self._render()
            if show_reason and self.reason:
                st.caption("推荐理由：" + self.reason)
            if self.warnings:
                st.warning("；".join(self.warnings))
            if show_code:
                st.markdown("**图表源码**（复制后把 `df` 换成你的数据变量即可）")
                st.code(self.code, language="python")
        else:
            if show_code:
                print(self.code)
            if show_reason and self.reason:
                print("推荐理由：" + self.reason)
            self._render()
        return self

    def _render(self) -> None:
        if len(self.charts) == 1:
            self.charts[0].show()
            return
        # 注意：show() 在包级 __init__ 里（render 模块只有 streamlit_show），
        # 这里延迟导入，避免模块加载期的循环依赖。
        from . import show as _show

        _show(
            *self.charts,
            cols=self.cols,
            title=self.title or None,
            desc=self.desc or None,
        )

    def to_html(self, inline: bool = True) -> str:
        """返回图表 / 看板的 HTML（源码见 :attr:`code`）。"""
        if len(self.charts) == 1:
            return self.charts[0].to_html(inline=inline)
        from .render import build_page

        return build_page(
            self.charts,
            inline=inline,
            title=self.title or None,
            desc=self.desc or None,
            cols=self.cols,
        )

    def save(self, path: str, inline: bool = True) -> str:
        """把图表 / 看板保存为 HTML，例如 ``result.save("chart.html")``。"""
        if len(self.charts) == 1:
            return self.charts[0].save(path, inline=inline)
        html = self.to_html(inline=inline)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        return path

    def __repr__(self) -> str:  # pragma: no cover - 仅调试用
        kinds = "+".join(str(p.get("chart")) for p in self.plan.get("charts", []))
        return "Suggestion(charts=%r, title=%r)" % (kinds, self.plan.get("title"))


# ---------------------------------------------------------------------------
# 主入口
# ---------------------------------------------------------------------------
def suggest(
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
) -> Suggestion:
    """让大模型根据数据说明挑对比图，并生成可直接复制的源码。

    与 1.8.0 相比，现在覆盖框架里全部“数据驱动”图表（KPI 卡片、下钻、
    地图、桑基、甘特、日历、热力、矩阵、进度条等），并且可以一次返回
    **多张图组成的看板**：把 ``kpi`` / ``group_kpi`` 和明细图放进同一个
    看板，给它们相同的 ``link`` 就能联动筛选。

    参数
    ----
    df : DataFrame
        数据集。
    aspect : str
        你想分析 / 对比的方向，例如 ``"对比各大区、各渠道的销售额"``。
    api_key, model, base_url, timeout :
        临时覆盖 :func:`init_llm` 的配置。
    data_desc : str, 可选
        已经生成好的数据说明；不传则自动调用 :func:`describe_dataframe`。
    show : bool, 可选
        默认 ``None``：在 Streamlit 中自动显示「图 + 源码」，其他环境只返回结果。
        显式传 ``True`` / ``False`` 可强制打开或关闭。
    var_name : str, 默认 ``"df"``
        生成源码时使用的 DataFrame 变量名。
    palette : str, 可选
        配色名称，见 ``edv.palette.names()``。
    theme : str, 可选
        ``"light"`` 或 ``"dark"``。
    max_rows : int
        生成数据说明时最多分析多少行。

    返回
    ----
    Suggestion
        包含 ``.charts``（图表列表）、``.chart``（第一张，兼容单图）、
        ``.code``、``.plan``、``.reason``、``.warnings``，
        以及 ``.show()`` / ``.to_html()`` / ``.save()``。

    示例
    ----
    >>> import eazy_data_viz as edv
    >>> edv.init_llm("sk-...")
    >>> result = edv.suggest(df, "用 KPI 卡片看总量，再按大区下钻到省份")
    >>> print(result.code)
    """
    if not isinstance(aspect, str) or not aspect.strip():
        raise SuggestError("aspect 不能为空，请描述你想分析/对比的数据方面。")
    aspect = aspect.strip()

    frame = ensure_frame(df)
    if frame is None or frame.empty or frame.shape[1] == 0:
        raise SuggestError("数据集为空，无法生成图表。")

    cfg = replace(_CONFIG)
    if model:
        cfg.model = model
    if base_url:
        cfg.base_url = base_url
    if timeout is not None:
        cfg.timeout = float(timeout)
    cfg.api_key = _resolve_key(api_key)

    description = (data_desc or "").strip() or describe_dataframe(frame, max_rows=max_rows)

    plan = _request_plan(aspect, description, cfg)

    warnings: List[str] = []
    try:
        charts_plan, board_title, board_desc, cols, plan_warnings = _normalise_plan(
            frame, aspect, plan
        )
        warnings.extend(plan_warnings)
    except _CannotBuild as exc:
        warnings.append("模型方案不可用（%s），已自动换图。" % exc)
        charts_plan, board_title, board_desc, cols, plan_warnings = _fallback_plan(
            frame, aspect
        )
        warnings.extend(plan_warnings)

    def build_all(items):
        built = []
        failed = []
        for chart_name, kwargs in items:
            call_kwargs = dict(kwargs)
            if theme in ("light", "dark"):
                call_kwargs["theme"] = theme
            try:
                built.append((chart_name, call_kwargs, _build_chart(frame, chart_name, call_kwargs)))
            except Exception as exc:  # 模型参数在库里仍可能触发边界情况
                failed.append((chart_name, exc))
        return built, failed

    built, failed = build_all(charts_plan)
    for chart_name, exc in failed:
        warnings.append("图表 `%s` 生成失败（%s），已跳过。" % (chart_name, exc))
    if not built:
        warnings.append("模型方案全部失败，已自动换图。")
        charts_plan, board_title, board_desc, cols, plan_warnings = _fallback_plan(
            frame, aspect
        )
        warnings.extend(plan_warnings)
        built, failed = build_all(charts_plan)
        if not built:
            raise SuggestError("图表生成失败：%s" % (failed[0][1] if failed else "未知错误"))

    chart_objs = [item[2] for item in built]
    final_plan = [
        (item[0], OrderedDict((k, v) for k, v in item[1].items() if k != "theme"))
        for item in built
    ]

    if palette:
        for obj in chart_objs:
            try:
                obj.palette(palette)
            except Exception as exc:
                warnings.append("配色 `%s` 不可用（%s），已使用默认配色。" % (palette, exc))
                break

    # 源码里保留 theme=dark（light 是默认值，不必写）
    code_charts = []
    for chart_name, kwargs in final_plan:
        code_kwargs = OrderedDict(kwargs)
        if theme == "dark":
            code_kwargs["theme"] = "dark"
        code_charts.append((chart_name, code_kwargs))
    code = _format_source(
        code_charts,
        var_name=var_name,
        palette=palette,
        title=board_title,
        desc=board_desc,
        cols=cols,
    )

    # 去掉 warning 里的重复项，保持顺序
    seen = set()
    unique_warnings = []
    for item in warnings:
        if item not in seen:
            seen.add(item)
            unique_warnings.append(item)

    plan_out: Dict[str, Any] = {
        "chart": final_plan[0][0] if final_plan else "",
        "params": dict(final_plan[0][1]) if final_plan else {},
        "charts": [
            {"chart": name, "params": dict(params)} for name, params in final_plan
        ],
        "title": board_title,
        "desc": board_desc,
        "cols": cols,
    }

    result = Suggestion(
        charts=chart_objs,
        code=code,
        plan=plan_out,
        description=description,
        aspect=aspect,
        reason=str(plan.get("reason") or "").strip()[:500],
        warnings=unique_warnings,
        title=board_title,
        desc=board_desc,
        cols=cols,
    )

    if show is None:
        from .render import is_streamlit

        show = is_streamlit()
    if show:
        result.show()
    return result
