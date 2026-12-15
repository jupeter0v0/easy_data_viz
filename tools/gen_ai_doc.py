# -*- coding: utf-8 -*-
"""生成组件库的机器可读 API 目录。

输出：
    docs/eazy_catalog.json   —— 机器可读（函数签名、参数、类型、示例）

AI_GUIDE.md 和 Agent Skill 单独维护，不由本脚本覆盖。

用法：
    python tools/gen_ai_doc.py
"""
from __future__ import annotations

import inspect
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import eazy_data_viz  # noqa: E402

DOCS = os.path.join(ROOT, "docs")

# 图表分类（顺序即文档顺序）
GROUPS = [
    ("核心指标", ["kpi", "group_kpi", "gauge", "ring_progress", "bullet", "target", "progress"]),
    ("趋势", ["line", "area", "area_pct", "combo", "sparkline", "theme_river", "gantt", "candlestick", "calendar"]),
    ("对比与排名", ["bar", "bar_pct", "waterfall", "pareto", "lollipop", "dumbbell", "slope",
                    "bump", "pictorial", "pyramid"]),
    ("结构与占比", ["pie", "rose", "funnel", "treemap", "sunburst", "tree", "tile"]),
    ("分布与关系", ["scatter", "histogram", "box", "heatmap", "matrix", "radar", "parallel",
                    "quadrant", "sankey", "graph", "trend"]),
    ("地图", ["geo_map", "beijing_map", "map_bubble", "map_flow"]),
    ("明细与文本", ["table", "wordcloud"]),
]

HELPERS = ["show", "dashboard", "Chart", "Dashboard", "sample_df", "help", "gallery",
           "set_palette", "palettes", "streamlit_dashboard", "streamlit_available",
           "column", "follow", "column_table", "reset_columns", "cached", "clear_cache",
           "cache_info", "use_cache", "suggest", "init_llm", "llm_config", "describe_dataframe"]

# 参数名的示例值（用 eazy_data_viz.sample_df() 的列）
EXAMPLE_LITERAL = {
    # 列名（字符串）
    "x": '"月份"', "y": '"销售额"', "y2": '"利润"', "color": '"产品"',
    "size": '"客户数"', "names": '"产品"', "values": '"销售额"', "value": '"销售额"',
    "column": '"销售额"', "source": '"渠道"', "target": '"产品"', "actual": '"销售额"',
    "period": '"期间"', "group": '"产品"', "spark": '"销售额"', "spark_x": '"月份"',
    "bar": '"销售额"', "line": '"利润"', "y1": '"上半年"', "y2_": '"下半年"',
    "date": '"日期"', "start": '"开始"', "end": '"结束"', "task": '"任务"',
    "label": '"全年销售额"', "title": '"我的看板"',
    # 结构 / 数值
    "path": '["大区", "省份"]', "dims": '["销售额", "订单数", "利润"]',
    "columns": '["月份", "大区", "销售额"]',
    "percent": "19.9", "max": "100", "min": "0",
    "agg": "'sum'", "fmt": "'compact'", "theme": "'light'",
    "delta": "0.128", "delta_label": '"同比"', "target_label": '"年度目标"',
    "unit": '"%"', "prefix": '"≈"', "hint": '"2024 全年 · 含税"',
    # 地图
    "region": '"省份"', "map": "'china'", "name_map": '{"广东": "广东省"}',
    "min_value": "0", "max_value": "100000", "zoom": "1.2",
}
COLUMN_PARAMS = set(EXAMPLE_LITERAL) - {"label", "title", "path", "dims", "columns",
                                        "percent", "max", "min", "agg", "fmt", "theme",
                                        "delta", "delta_label", "target_label",
                                        "unit", "prefix", "hint"}
SINGLE_VALUE_FUNCS = {"gauge", "ring_progress"}
POSITIONAL_SKIP = {"self", "cls", "kwargs"}


EXAMPLES = {
    "kpi": 'kpi(df, value="销售额", label="全年销售额", delta=0.128, target=2000000)',
    "group_kpi": 'group_kpi(df, names="大区", values="销售额", title="大区概况")',
    "combo": 'combo(df, x="月份", bar="销售额", line="利润")',
    "heatmap": 'heatmap(df, x="月份", y="大区", value="销售额")',
    "pie": 'pie(df, names="产品", values="销售额", donut=True)',
    "scatter": 'scatter(df, x="订单数", y="销售额", size="客户数")',
    "radar": 'radar(df, x="产品", y="销售额", color="大区")',
    "parallel": 'parallel(df, dims=["销售额", "订单数", "利润"])',
    "matrix": 'matrix(df, columns=["销售额", "订单数", "利润", "客户数"])',
    "table": 'table(df, columns=["月份", "大区", "销售额"], limit=10)',
    "wordcloud": 'wordcloud(df, names="城市", values="销售额", top_n=20)',
    "gauge": 'gauge(19.9, label="利润率", min=0, max=40, fmt="percent")',
    "ring_progress": 'ring_progress(78, label="年度目标达成率")',
    "slope": 'slope(df, x="月份", y="销售额", color="产品")',
    "treemap": 'treemap(df, path=["大区", "省份"], value="销售额")',
    "sunburst": 'sunburst(df, path=["大区", "省份"], value="销售额")',
    "sankey": 'sankey(df, path=["大区", "渠道", "产品"], value="销售额")',
    "column": 'column(金额="sum", 客户名称="unique")',
    "follow": 'follow()',
    "box": 'box(df, x="渠道", y="销售额")',
    "histogram": 'histogram(df, column="销售额", bins=24)',
    "area_pct": 'area_pct(df, x="月份", y="销售额", color="产品")',
    "bar_pct": 'bar_pct(df, x="月份", y="销售额", color="渠道")',
    "bar": 'bar(df, x="大区", y="销售额", color="渠道", stack=True)',
    "line": 'line(df, x="月份", y="销售额", color="产品", smooth=True)',
    "waterfall": 'waterfall(df, x="产品", y="销售额", total=True)',
    "progress": 'progress(df, x="大区", y="销售额")',
    "bullet": 'bullet(df, x="大区", actual="销售额", target_value=500000)',
    "target": 'target(df, x="大区", actual="销售额", target_value=500000)',
    "sparkline": 'sparkline(df, x="月份", y="销售额", group="渠道")',
    "theme_river": 'theme_river(df, x="月份", color="产品", value="销售额")',
    "calendar": 'calendar(df, date="日期", value="销售额")',
    "dumbbell": 'dumbbell(df, x="大区", y1="销售额", y2="利润")',
    "quadrant": 'quadrant(df, x="订单数", y="销售额", color="大区")',
    "trend": 'trend(df, x="客户数", y="利润", color="产品")',
    "geo_map": 'geo_map(df, region="省份", value="销售额")',
    "beijing_map": 'beijing_map(pd.DataFrame({"区": ["朝阳区", "海淀区"], '
                   '"销售额": [128, 142]}), region="区", value="销售额")',
    "map_bubble": 'map_bubble(df, region="城市", value="销售额")',
    "map_flow": 'map_flow(pd.DataFrame({"出发城市": ["北京市", "上海市", "广州市"], '
                '"到达城市": ["广州市", "成都市", "上海市"], "件数": [320, 280, 260]}), '
                'source="出发城市", target="到达城市", value="件数")',
    "gantt": 'gantt(pd.DataFrame({"任务": ["调研", "开发"], "开始": ["2024-01-01", "2024-02-01"], '
             '"结束": ["2024-02-01", "2024-05-01"], "部门": ["产品", "研发"]}), '
             'task="任务", start="开始", end="结束", color="部门")',
    "candlestick": 'candlestick(pd.DataFrame({"日期": ["2024-01-01", "2024-01-02"], '
                   '"开盘": [10.0, 10.6], "最高": [10.9, 11.2], "最低": [9.8, 10.2], '
                   '"收盘": [10.6, 10.7]}), date="日期", open="开盘", high="最高", '
                   'low="最低", close="收盘")',
}


def _example(name, sig):
    if name in EXAMPLES:
        return "eazy_data_viz." + EXAMPLES[name]
    parts = []
    for pname, p in sig.parameters.items():
        if pname in POSITIONAL_SKIP:
            continue
        required = (p.default is p.empty and
                    p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY))
        if pname == "data":
            parts.append("df")
            continue
        if not required:
            continue
        if pname in ("value", "percent") and (name in SINGLE_VALUE_FUNCS or pname == "percent"):
            parts.append("19.9")
            continue
        if pname in EXAMPLE_LITERAL:
            parts.append("%s=%s" % (pname, EXAMPLE_LITERAL[pname]))
            continue
        parts.append("%s=%s" % (pname, '"%s"' % pname if pname in COLUMN_PARAMS else "0"))
    return "eazy_data_viz.%s(%s)" % (name, ", ".join(parts))


def _jsonable_default(d):
    if d is inspect.Parameter.empty:
        return None
    if isinstance(d, (str, int, float, bool)) or d is None:
        return d
    return repr(d)


def describe(fn, name, *, include_example=True):
    sig = inspect.signature(fn)
    params = []
    for pname, p in sig.parameters.items():
        params.append({
            "name": pname,
            "kind": str(p.kind).replace("Parameter.", "").lower(),
            "default": _jsonable_default(p.default),
            "required": p.default is p.empty and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD),
        })
    doc = (inspect.getdoc(fn) or "").strip()
    summary = doc.split("\n\n")[0].replace("\n", " ") if doc else ""
    return {
        "name": name,
        "signature": "%s%s" % (name, str(sig)),
        "params": params,
        "summary": summary,
        "doc": doc,
        "example": _example(name, sig) if include_example else None,
    }


def main():
    os.makedirs(DOCS, exist_ok=True)
    chart_index = {}
    for fname in dir(eazy_data_viz):
        if fname.startswith("_"):
            continue
        obj = getattr(eazy_data_viz, fname)
        if inspect.isfunction(obj) and fname not in HELPERS:
            try:
                chart_index[fname] = describe(obj, fname)
            except (TypeError, ValueError):
                pass

    groups = []
    used = set()
    for gname, names in GROUPS:
        items = [chart_index[n] for n in names if n in chart_index]
        used.update(i["name"] for i in items)
        groups.append({"group": gname, "charts": items})
    rest = [v for k, v in sorted(chart_index.items()) if k not in used]
    if rest:
        groups.append({"group": "其他", "charts": rest})

    helpers = {}
    for hname in HELPERS:
        obj = getattr(eazy_data_viz, hname, None)
        if obj is None:
            continue
        try:
            helpers[hname] = describe(obj, hname, include_example=False)
        except (TypeError, ValueError):
            pass
    palettes = []
    for pname in eazy_data_viz.palette.names():
        p = eazy_data_viz.palette.get(pname)
        palettes.append({k: p[k] for k in ("label", "desc", "best_for", "colors") if k in p})

    catalog = {
        "name": "eazy_data_viz",
        "version": getattr(eazy_data_viz, "__version__", "0"),
        "summary": "将 pandas 数据渲染为交互式 HTML 图表或 Streamlit 看板，支持浏览器端下钻与联动。",
        "install": "pip install -e .   # 或构建 wheel: python -m pip wheel . --no-deps",
        "quickstart": [
            "import eazy_data_viz",
            "df = eazy_data_viz.sample_df()                 # 或你自己的 DataFrame",
            'chart = eazy_data_viz.bar(df, x="大区", y="销售额")',
            'eazy_data_viz.dashboard(chart).save("dash.html")',
        ],
        "conventions": {
            "data": "常用图表接收 pandas.DataFrame；单值图和部分 KPI 也接受标量，详见各函数签名",
            "columns": "x/y/color/names/values 等参数都传【列名字符串】，不要传 Series 或 JSON",
            "agg": list(eazy_data_viz.AGGS),
            "derived": 'kpi(df, metrics={"销售额": "销售额", "订单数": "订单数"}, '
                       'expr="销售额 / 订单数") 由其它指标算出的比率（客单价 / 吨均价 / 人均）；'
                       "分母可用 count 汇总或某列 unique 数，联动后按筛选结果重算",
            "fmt": list(eazy_data_viz.FORMATS),
            "theme": ["light", "dark"],
            "return": "所有图表函数返回 eazy_data_viz.Chart（.to_html() / .save(path) / .show()）",
            "dashboard": "同一 Streamlit 页面中可分开 show；导出一个联动 HTML 用 eazy_data_viz.dashboard(c1, c2)",
            "drill": 'drill=["大区","省份"] 点击柱子逐级下钻',
            "link": 'link="g1" 同一页面、同一组名的图按联动方向筛选',
        },
        "palettes": palettes,
        "default_palette": eazy_data_viz.palette.DEFAULT_PALETTE,
        "groups": groups,
        "helpers": helpers,
        "chart_types": sorted(chart_index),
    }
    jpath = os.path.join(DOCS, "eazy_catalog.json")
    with open(jpath, "w", encoding="utf-8", newline="\r\n") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("写出", jpath, os.path.getsize(jpath), "bytes")


if __name__ == "__main__":
    main()
