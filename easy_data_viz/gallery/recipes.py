"""Runnable source of truth for both galleries and the chart examples."""
import ast
from dataclasses import dataclass
from inspect import getsource
from textwrap import dedent
from typing import Callable

import pandas as pd

import easy_data_viz as edv


@dataclass(frozen=True)
class Recipe:
    key: str
    category: str
    title: str
    note: str
    build: Callable
    scenario: bool

    @property
    def label(self):
        return f"{self.title} · {self.key}"

    def source(self, output="show"):
        """Extract a copy-paste script from the real factory, not a second example."""
        function = dedent(getsource(self.build))
        definition = ast.parse(function).body[-1]
        result = definition.body[-1]
        if not isinstance(result, ast.Return):
            raise ValueError(f"{self.key} must end with a return statement")
        lines = function.splitlines()
        body = dedent("\n".join(lines[definition.body[0].lineno - 1:result.end_lineno]))
        prefix, separator, call = body.rpartition("\nreturn ")
        if not separator:
            prefix, call = "", body[len("return "):]
        names = {node.id for node in ast.walk(definition) if isinstance(node, ast.Name)}
        blocks = [("import pandas as pd\n" if "pd" in names else "") + "import easy_data_viz as edv"]
        if "df" in names:
            blocks.append("df = edv.sample_df(rows=720)")
        if prefix:
            blocks.append(prefix)
        blocks.append("figure = " + call)
        if output == "show":
            blocks.append("figure.show()")
        elif output != "build":
            raise ValueError(f"unknown output mode: {output}")
        return "\n\n".join(blocks) + "\n"


RECIPES = []
CATEGORIES = ("组合场景", "核心指标", "趋势", "对比与排名", "占比与层级", "分布与关系", "地图", "明细与文本")


def recipe(category, title, note, *, scenario=False):
    """登记一个可运行案例；category 代表首先要解决的问题。"""
    def register(build):
        RECIPES.append(Recipe(build.__name__, category, title, note, build, scenario))
        return build
    return register


def select_recipes(category="", query=""):
    """Match name, API, or analytical question using whitespace-separated terms."""
    terms = query.casefold().split()
    return [
        item for item in RECIPES
        if (not category or item.category == category)
        and all(term in f"{item.label} {item.category} {item.note}".casefold() for term in terms)
    ]


@recipe("组合场景", "销售驾驶舱：从总览到明细", "点击大区柱子；同比卡片按该大区重算，趋势和明细同步筛选。", scenario=True)
def sales_cockpit(df):
    prior = df.assign(年=2023, 销售额=df["销售额"] * 0.88)
    data = pd.concat([prior, df.assign(年=2024)], ignore_index=True)
    return edv.dashboard(
        edv.kpi(data, value="销售额", label="本年销售额", link=("sales", "in"), spark="销售额", spark_x="月份", fmt="compact",
                compare={"年": [2024, 2023], "period": "月份", "base_label": "上年同期"}),
        edv.bar(df, x="大区", y="销售额", link=("sales", "out"), title="按大区筛选", labels=True, height=218, xtitle="", ytitle=""),
        edv.line(df, x="月份", y="销售额", link=("sales", "in"), title="本年走势", height=252, xtitle="", ytitle=""),
        edv.table(df, columns=["月份", "大区", "产品", "销售额"], limit=12,
                  index=True, bar="销售额", max_rows=len(df), link=("sales", "in"), title="本年明细", height=252),
        title="销售驾驶舱", cols=2, hints=True, card_style="card",
    )


@recipe("组合场景", "从大区下钻到城市", "点柱子下钻一层，再用图上的返回键退一级。下钻是单图内的层级导航，不等同于跨图筛选。", scenario=True)
def drill(df):
    return edv.bar(df, x="大区", y="销售额", drill=["大区", "省份", "城市"],
                   title="大区 → 省份 → 城市")


@recipe("组合场景", "点击 KPI 切换图表指标", "点「订单数」卡片，让柱图从看金额切到看订单数；两个指标各自聚合。", scenario=True)
def metric_switch(df):
    return edv.dashboard(
        edv.kpi(df, value="销售额", agg="sum", label="销售额", metric="sales_amount"),
        edv.kpi(df, value="订单数", agg="sum", label="订单数", metric="order_count"),
        edv.bar(df, x="月份", y=edv.follow("销售额"), title="按月查看当前指标"),
        cols=2, card_style="card",
    )


@recipe("组合场景", "同比：比较两个年份的同一月份", "柱顶同比按月份比较；请用明确的年份系列，并保留本年与上年两份数据。", scenario=True)
def yoy_bar(df):
    prior = df.assign(年="2023", 销售额=df["销售额"] * 0.88)
    data = pd.concat([prior, df.assign(年="2024")], ignore_index=True)
    return edv.bar(data, x="月份", y="销售额", color="年", yoy=True, title="月销售额同比")


@recipe("组合场景", "配色：在同一套色板里突出重点", "同一维度用固定的类目配色；有 color 分组时，colors 的键是系列名。", scenario=True)
def color_highlight(df):
    focus = {"华东": "#b91c1c"}
    return edv.dashboard(
        edv.bar(df, x="大区", y="销售额", colors=focus, title="只强调华东柱"),
        edv.line(df, x="月份", y="销售额", color="大区", colors=focus,
                 title="同一个地区沿用同一强调色"),
        palette="tableau", cols=2, card_style="card",
    )


@recipe("核心指标", "销售额与目标", "主数值看销售额合计，进度看实际除以目标；目标与销售额必须同单位。")
def kpi(df):
    return edv.kpi(df, value="销售额", agg="sum", label="销售额",
                   target=850_000, fmt="compact", spark="销售额", spark_x="月份")


@recipe("核心指标", "并排看各大区销售额", "把同一个口径按大区聚合为一组卡片，适合一眼比较少量类目。")
def group_kpi(df):
    return edv.group_kpi(df, names="大区", values="销售额", agg="sum", title="各大区销售额")


@recipe("核心指标", "仪表盘：利润率", "这里传的是 0–30 刻度上的百分数；利润率用总利润除以总销售额，不取逐行比率的平均。")
def gauge(df):
    margin_pct = df["利润"].sum() / df["销售额"].sum() * 100
    return edv.gauge(float(margin_pct), label="利润率", max=30, fmt="percent")


@recipe("核心指标", "进度环：本月目标达成率", "只有一个实际值和一个目标时，用紧凑的进度环。")
def ring_progress(df):
    return edv.ring_progress(78, max=100, label="本月目标达成率")


@recipe("核心指标", "进度条列表：地区共用目标", "每个大区对应一个实际值，横向统一对照 25 万元的目标。")
def progress(df):
    return edv.progress(df, x="大区", y="销售额", max=250_000, title="大区销售目标达成")


@recipe("趋势", "折线图：各渠道月度走势", "以月份为横轴、销售额为度量，渠道为系列；按时间顺序读变化。")
def line(df):
    return edv.line(df, x="月份", y="销售额", color="渠道", title="渠道销售额趋势")


@recipe("趋势", "面积图：月度订单数", "突出随时间变化的规模，单系列更容易阅读。")
def area(df):
    return edv.area(df, x="月份", y="订单数", title="各月订单数")


@recipe("占比与层级", "百分比面积图：产品结构变化", "每个月合计 100%，适合看结构迁移；看绝对规模请另配折线图。")
def area_pct(df):
    return edv.area_pct(df, x="月份", y="销售额", color="产品", title="各月产品销售额占比")


@recipe("占比与层级", "百分比柱图：渠道份额", "每根柱子归一到 100%，比较不同地区的渠道分布。")
def bar_pct(df):
    return edv.bar_pct(df, x="大区", y="销售额", color="渠道", title="各大区渠道份额")


@recipe("趋势", "主题河流：产品贡献随时间变化", "看多个非负系列的整体形态；准确比较具体数值更适合折线图。")
def theme_river(df):
    return edv.theme_river(df, x="月份", color="产品", value="销售额", title="产品贡献变迁")


@recipe("趋势", "迷你折线：逐渠道观察变化", "每个渠道一小段走势，快速看上升、下降和拐点。")
def sparkline(df):
    return edv.sparkline(df, x="月份", y="销售额", group="渠道", title="各渠道月度走势")


@recipe("分布与关系", "回归线：销售额和利润相关吗", "只展示数据关联，不能用斜率推出因果。")
def trend(df):
    return edv.trend(df, x="销售额", y="利润", color="产品", title="销售额与利润的关系")


@recipe("趋势", "组合图：同时看销售额和利润", "两类指标共用月份轴；阅读前先核对轴的单位和刻度。")
def combo(df):
    return edv.combo(df, x="月份", bar="销售额", line="利润", title="月销售额与利润")


@recipe("趋势", "K 线：每日开、高、低、收", "需要一行一个交易日，并提供同一计价单位的四个价格字段。")
def candlestick(df):
    prices = pd.DataFrame(
        [("2024-01-02", 102, 108, 99, 107), ("2024-01-03", 108, 111, 101, 103),
         ("2024-01-04", 103, 106, 100, 105), ("2024-01-05", 105, 112, 104, 110)],
        columns=["日期", "开盘", "最高", "最低", "收盘"],
    )
    return edv.candlestick(prices, date="日期", open="开盘", high="最高", low="最低", close="收盘",
                           title="示例行情 OHLC")


@recipe("趋势", "日历热力图：按日找异常", "颜色代表每天的销售总额；没有记录的格子不一定代表销售额为零。")
def calendar(df):
    return edv.calendar(df, date="日期", value="销售额", agg="sum", title="每日销售额日历")


@recipe("对比与排名", "横向条形图：省份销售排行", "用降序与 Top N 聚焦头部地区，横向排版给地名留空间。")
def bar(df):
    return edv.bar(df, x="省份", y="销售额", agg="sum", sort="desc", top_n=8,
                   horizontal=True, labels=True, title="省份销售排行")


@recipe("对比与排名", "瀑布图：变化从哪里来", "输入的是每个因素的增量（允许负数），最后一项展示这些增量合计。")
def waterfall(df):
    change = pd.DataFrame({"因素": ["新客", "复购", "退货", "折让"],
                           "净销售额变动": [180_000, 95_000, -30_000, -22_000]})
    return edv.waterfall(change, x="因素", y="净销售额变动", sort="none",
                         total=True, title="净销售额变动拆解")


@recipe("对比与排名", "帕累托图：头部地区贡献多少", "柱子看各省销售额，累计线用来判断份额是否集中。")
def pareto(df):
    return edv.pareto(df, x="省份", y="销售额", title="各省销售额贡献与累计占比")


@recipe("对比与排名", "棒棒糖图：轻量产品对比", "用圆点位置比较同一个度量，适合少量产品。")
def lollipop(df):
    return edv.lollipop(df, x="产品", y="销售额", title="产品销售额对比")


@recipe("对比与排名", "哑铃图：实际离目标多远", "一行一地区，两列相同单位；线段代表实际和目标的差距。")
def dumbbell(df):
    regions = df.groupby("大区", as_index=False)["销售额"].sum()
    regions["目标"] = regions["大区"].map({"华北": 220_000, "华东": 260_000,
                                            "华南": 135_000, "西部": 130_000})
    return edv.dumbbell(regions, x="大区", y1="销售额", y2="目标",
                        series_names=["实际", "目标"], title="实际与目标的差距")


@recipe("对比与排名", "斜率图：上下半年方向变化", "每个产品在两期各有一个聚合值；线条向上表示该指标升高。")
def slope(df):
    half = df.assign(期间=df["日期"].dt.month.le(6).map({True: "上半年", False: "下半年"}))
    return edv.slope(half, x="产品", y="销售额", color="期间", title="产品销售额半年变化")


@recipe("对比与排名", "排名变化图：各产品每月第几名", "只比较排名，不能把名次差解释成销售额差；查看差额请配趋势图。")
def bump(df):
    return edv.bump(df, x="月份", y="订单数", group="产品", title="产品月度订单排名")


@recipe("对比与排名", "子弹图：各省对照同一个目标", "一种更紧凑的实际与目标对比；目标在此例中是统一的 10 万元。")
def bullet(df):
    return edv.bullet(df, x="省份", actual="销售额", target_value=100_000, title="省份销售进度")


@recipe("对比与排名", "目标对比：目标值各地区不同", "示例先按地区聚合实际值再补目标，避免把同一个目标随明细行重复加总。")
def target(df):
    regions = df.groupby("大区", as_index=False)["销售额"].sum()
    regions["目标"] = regions["大区"].map({"华北": 220_000, "华东": 260_000,
                                            "华南": 135_000, "西部": 130_000})
    return edv.target(regions, x="大区", actual="销售额", target="目标", title="地区销售额及目标")


@recipe("对比与排名", "象形柱：用重复图形强调规模", "可用于展示性报表；需要精确读数时，保留数据标签或用普通柱图。")
def pictorial(df):
    return edv.pictorial(df, x="大区", y="订单数", symbol="rect", title="按大区看订单量")


@recipe("占比与层级", "金字塔：会员等级人数", "展示有层次的群体规模，不把不同等级误当成漏斗转化步骤。")
def pyramid(df):
    levels = pd.DataFrame({"等级": ["钻石", "黄金", "白银", "普通"], "会员数": [70, 260, 530, 920]})
    return edv.pyramid(levels, names="等级", values="会员数", title="会员等级分布")


@recipe("对比与排名", "漏斗：商机转化", "阶段要来自同一批业务流转；本例的各阶段本身按数量递减。")
def funnel(df):
    pipeline = pd.DataFrame({"阶段": ["咨询", "报价", "签约", "回款"], "商机数": [1000, 620, 250, 190]})
    return edv.funnel(pipeline, names="阶段", values="商机数", title="同一批商机的流转")


@recipe("占比与层级", "环形图：少量产品各占多少", "用于非负、互斥且可加总的类别；近似份额用横条更容易比。")
def pie(df):
    return edv.pie(df, names="产品", values="销售额", donut=True, title="产品销售额构成")


@recipe("占比与层级", "玫瑰图：渠道规模对比", "用扇区半径突出规模差异；如果重点是精确比较，优先使用条形图。")
def rose(df):
    return edv.rose(df, names="渠道", values="销售额", title="渠道销售规模")


@recipe("占比与层级", "矩形树图：大区里有哪些省份", "块面积代表规模，path 从上级到下级排列。")
def treemap(df):
    return edv.treemap(df, path=["大区", "省份"], value="销售额", title="大区与省份销售构成")


@recipe("占比与层级", "旭日图：从区域看到产品", "圆心到外圈依次对应路径上的层级；类目太多时先缩小范围。")
def sunburst(df):
    return edv.sunburst(df, path=["大区", "渠道", "产品"], value="销售额",
                        title="大区 → 渠道 → 产品")


@recipe("占比与层级", "树图：显示大区和省份的从属关系", "适合看结构与路径；比较份额时用矩形树图或旭日图。")
def tree(df):
    return edv.tree(df, path=["大区", "省份"], value="销售额", title="大区下属省份")


@recipe("占比与层级", "瓦片图：给销售额排一张色卡", "在紧凑视图里用色深区分地区规模，具体值看标签。")
def tile(df):
    return edv.tile(df, names="省份", values="销售额", top_n=8, title="省份销售瓦片")


@recipe("分布与关系", "直方图：单条记录的销售额集中在哪", "组距数量影响观感；想对比产品分布，可用同尺度箱线图。")
def histogram(df):
    return edv.histogram(df, column="销售额", bins=16, title="记录级销售额分布")


@recipe("分布与关系", "箱线图：不同产品的销售额离散度", "对照中位数、四分位区间和异常点，不只比较平均值。")
def box(df):
    return edv.box(df, x="产品", y="销售额", title="按产品比较销售额分布")


@recipe("分布与关系", "气泡散点：销售额、利润和订单数", "横轴看销售额，纵轴看利润，点大小看订单数，颜色识别产品。")
def scatter(df):
    return edv.scatter(df, x="销售额", y="利润", size="订单数", color="产品",
                       title="每条记录的销售额与利润")


@recipe("分布与关系", "四象限：按城市比较规模和利润率", "先按城市汇总计算利润率再分区；图的分区线不自动代表企业目标。")
def quadrant(df):
    cities = df.groupby(["城市", "大区"], as_index=False)[["销售额", "利润"]].sum()
    cities["利润率（%）"] = cities["利润"] / cities["销售额"] * 100
    return edv.quadrant(cities, x="销售额", y="利润率（%）", color="大区",
                        title="各城市销售规模与利润率")


@recipe("分布与关系", "热力图：哪个大区在哪个月突出", "色深表示大区和月份交叉后的销售额；保留相同色阶后再对比。")
def heatmap(df):
    return edv.heatmap(df, x="月份", y="大区", value="销售额", agg="sum",
                       title="月份 × 大区销售额")


@recipe("分布与关系", "相关矩阵：多列一起看相关系数", "相关性只作筛查线索，不作为业务因果证据。")
def matrix(df):
    return edv.matrix(df, columns=["销售额", "订单数", "利润", "客户数"], title="经营字段相关矩阵")


@recipe("分布与关系", "雷达图：用同一量纲比较渠道", "每根轴都是一种产品的平均销售额；避免把金额和百分比直接放在同一尺度。")
def radar(df):
    return edv.radar(df, x="产品", y="销售额", color="渠道", agg="mean", title="渠道产品表现")


@recipe("分布与关系", "平行坐标：多个度量同时比较", "先按大区求均值，避免每条明细都画成线；不同轴的量纲可以不同。")
def parallel(df):
    regions = df.groupby("大区", as_index=False)[["销售额", "利润", "订单数"]].mean()
    return edv.parallel(regions, dims=["销售额", "利润", "订单数"], color="大区",
                        title="各大区平均表现")


@recipe("分布与关系", "桑基图：渠道流向产品", "路径定义相邻的流向层级；边宽代表流量，不能把相邻层的金额再次相加。")
def sankey(df):
    return edv.sankey(df, path=["大区", "渠道", "产品"], value="销售额",
                      title="大区 → 渠道 → 产品的销售流向")


@recipe("分布与关系", "关系图：渠道共用了哪些城市", "适合读连接关系；用少量边做演示，避免密集成团。")
def graph(df):
    edges = pd.DataFrame({"渠道": ["直销", "直销", "渠道代理", "渠道代理", "线上商城"],
                          "城市": ["北京市", "成都市", "成都市", "广州市", "北京市"],
                          "金额": [40, 35, 29, 22, 18]})
    return edv.graph(edges, source="渠道", target="城市", value="金额", title="渠道与城市连接")


@recipe("趋势", "甘特图：项目分工和时间重叠", "一条记录一个任务，准备可解析的开始和结束日期。")
def gantt(df):
    plan = pd.DataFrame(
        [("门店需求", "2024-01-03", "2024-01-16", "业务"),
         ("看板开发", "2024-01-15", "2024-02-02", "信息"),
         ("上线验收", "2024-02-02", "2024-02-15", "运营")],
        columns=["任务", "开始", "结束", "部门"],
    )
    return edv.gantt(plan, task="任务", start="开始", end="结束", color="部门", title="看板交付计划")


@recipe("明细与文本", "明细表：给图上的异常核对原始记录", "表按指定列和行数展示；这个示例用数据条标出金额高低。")
def table(df):
    return edv.table(df, columns=["日期", "大区", "产品", "销售额"], limit=12,
                     index=True, bar="销售额", max_rows=len(df), title="销售明细（前 12 行）")


@recipe("明细与文本", "词云：关键词出现频次", "传入已经提取的关键词与频次；词云不会替你分词或判断文本含义。")
def wordcloud(df):
    words = pd.DataFrame({"关键词": ["配送", "库存", "交期", "包装", "发票", "结算", "价格", "客服", "质量"],
                          "频次": [40, 33, 24, 20, 17, 15, 13, 10, 8]})
    return edv.wordcloud(words, names="关键词", values="频次", title="服务反馈关键词")


@recipe("地图", "中国地图：各省销售额填色", "省份名称要能匹配地图；没有数据的行政区不要按 0 解读。")
def geo_map(df):
    return edv.geo_map(df, region="省份", value="销售额", map="china", title="省份销售分布")


@recipe("地图", "北京地图：城区订单量", "区级数据使用 beijing_map；省市级图与区级图不要混用。")
def beijing_map(df):
    districts = pd.DataFrame({"区": ["朝阳区", "海淀区", "西城区", "东城区", "丰台区"],
                              "订单": [510, 420, 230, 160, 300]})
    return edv.beijing_map(districts, region="区", value="订单", title="北京各区订单量")


@recipe("地图", "城市气泡：按坐标定位订单", "使用库能识别的城市名称，气泡大小读销售额；不是把省区整体填色。")
def map_bubble(df):
    return edv.map_bubble(df, region="城市", value="销售额", title="城市销售额气泡")


@recipe("地图", "城市飞线：看发货地到收货地", "起点和终点应在同一地图；重复路线的件数在此例按 sum 聚合。")
def map_flow(df):
    shipments = pd.DataFrame({
        "发货地": ["北京市", "北京市", "北京市", "广州市", "上海市"],
        "收货地": ["上海市", "上海市", "广州市", "成都市", "杭州市"],
        "件数": [110, 30, 75, 120, 45],
    })
    return edv.map_flow(shipments, source="发货地", target="收货地", value="件数",
                        agg="sum", title="发货地 → 收货地")


@recipe("地图", "世界地图：跨国市场规模", "区域列是国家而不是城市，指定 map='world'，演示数值不代表真实业务。", scenario=True)
def world_map(df):
    markets = pd.DataFrame({"国家": ["中国", "美国", "德国", "日本"], "销售额": [95, 55, 33, 48]})
    return edv.geo_map(markets, region="国家", value="销售额", map="world", title="跨国市场销售额")
