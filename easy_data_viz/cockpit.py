"""从列名生成可继续组合的驾驶舱。"""
from . import frame
from .chart import bar, kpi, line, pie
from .charts_extra import table
from .render import Dashboard, dashboard


def _names(items, param):
    if not isinstance(items, (list, tuple)) or not items:
        raise ValueError(f"{param} 需要非空列名列表")
    if not all(isinstance(item, str) and item.strip() for item in items):
        raise ValueError(f"{param} 需要非空列名")
    if len(set(items)) != len(items):
        raise ValueError(f"{param} 不允许重复列")
    return list(items)


def cockpit(data, value, *, by, time=None, split=None, metrics=None,
            target=None, detail=None, title=None, link="cockpit",
            palette="coast", theme="light") -> Dashboard:
    """按主指标、层级和可选的时间、构成维度搭建联动看板。

    >>> import easy_data_viz as edv
    >>> board = edv.cockpit(edv.sample_df(), "销售额", by=["大区", "省份", "城市"],
    ...                     time="月份", split="渠道", metrics=["利润", "订单数"])

    指标按行求和。target 可为固定数字或可加总的目标列。detail=False 隐藏明细，
    或指定要显示的列。联动所需的维度仍会嵌入导出文件。
    """
    df = frame.ensure_frame(data)
    levels = _names([by] if isinstance(by, str) else by, "by")
    extra = [] if metrics is None or (isinstance(metrics, (tuple, list)) and not metrics) else _names(metrics, "metrics")
    measures = _names([value] + extra, "指标")
    if len(extra) > 3:
        raise ValueError("metrics 最多支持 3 个附加指标")
    if not isinstance(link, str) or not link.strip():
        raise ValueError("link 需要非空组名")
    _names([v for v in (time, split) if v is not None] or levels, "维度")
    dims = levels + [c for c in (time, split) if c is not None]
    targets = [target] if isinstance(target, str) else []
    required = _names(list(dict.fromkeys(dims + measures + targets)), "看板字段")
    visible = required if detail is None else [] if detail is False else _names(detail, "detail")
    columns = list(dict.fromkeys(required + visible))
    for col in columns:
        frame.require_column(df, col, "看板")
    if len(columns) > frame.MAX_COLS:
        raise ValueError(f"联动看板最多支持 {frame.MAX_COLS} 列，请精简明细列")
    # 同一份投影保留所有联动维度，并避免嵌入无关字段。
    data = df.loc[:, columns]
    charts = [
        kpi(data, value=m, label=m, spark=m if time else None, spark_x=time,
            target=target if i == 0 else None, accent=i, link=(link, "in"),
            agg="sum", fmt="compact", height=144 if target is not None else 120)
        for i, m in enumerate(measures)
    ]
    drill = levels if len(levels) > 1 else None
    charts.append(bar(data, x=levels[0], y=value, drill=drill, agg="sum",
                      link=link, title=f"{levels[0]} · {value}", height=280))
    if time:
        charts.append(line(data, x=time, y=value, link=link, agg="sum",
                           title=f"{value}趋势", height=280))
    if split:
        charts.append(pie(data, names=split, values=value, donut=True, agg="sum",
                          link=link, title=f"{split}构成", height=280))
    layout = [len(measures), len(charts) - len(measures)]
    if visible:
        charts.append(table(data, columns=visible, link=link, title="业务明细",
                            index=True, bar=value if value in visible else None, height=320))
        layout.append(1)
    return dashboard(*charts, layout=layout, direction="v", card_style="card",
                     palette=palette, theme=theme, crossfilter=True,
                     title=title or f"{value}概览",
                     desc=" → ".join(levels) + "  ·  点击图表或明细分类可交叉筛选")
