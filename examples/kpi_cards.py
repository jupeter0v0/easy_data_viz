"""同屏演示：动态同比、点卡换指标、派生口径和静态指标。"""

from _demo import YOY, edv, save_page, two_year_sales


def build(df):
    current = df.loc[df["年度"] == "2025年"]
    baseline = df.loc[(df["年度"] == "2024年") & df["月份"].isin(current["月份"])]
    return edv.dashboard(
        # compare 要收到两个时期；点图筛选后，卡片从剩余行重算。
        edv.kpi(df, value="销售额", label="销售额", compare=YOY, metric="sales",
                link="kpi", spark="销售额", spark_x="月份"),
        edv.kpi(df, value="利润", label="利润", compare=YOY, metric="profit",
                link="kpi", spark="利润", spark_x="月份", accent=1),
        # 先各算分子、分母的合计再除。派生指标不设 metric。
        edv.kpi(df, metrics={"收入": "销售额", "订单": "订单数"}, expr="收入 / 订单",
                label="客单价", fmt="currency", compare=YOY, link="kpi", accent=2),
        edv.kpi(3.4, label="退货率 · 静态演示", fmt="percent", delta=-0.086,
                delta_label="同比", inverse=True, hint="下降视为改善；不跟随图表过滤"),
        # 独立卡显示基期绝对值，和动态同比卡共享完全相同的图内筛选。
        edv.kpi(baseline, value="销售额", label="去年同期销售额",
                link="kpi", hint="2024 年与本期对应的月份"),
        edv.kpi(baseline, value="利润", label="去年同期利润",
                link="kpi", hint="2024 年与本期对应的月份", accent=1),
        edv.bar(current, x="大区", y=edv.follow("销售额"), link="kpi", title="本期区域对比"),
        edv.line(current, x="月份", y=edv.follow("销售额"), link="kpi", title="本期月度趋势"),
        grid=(3, 4), layout=[[1, 1]] * 4 + [[1, 2]] * 4,
        title="KPI 卡片实验室",
        desc="点「利润」切换两张图的指标；点一个大区，前三张卡片重算，但退货率不变。",
        card_style="card", hints=True,
    )


if __name__ == "__main__":
    save_page(build(two_year_sales()), "kpi_cards.html")
