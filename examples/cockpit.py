"""经营驾驶舱：先看 KPI，再定位区域和渠道，最后核对明细。"""

from _demo import SALES_LINK, YOY, edv, save_page, two_year_sales


def build(df):
    current = df.loc[df["年度"] == "2025年"]
    comparable = df.loc[df["月份"].isin(current["月份"])]
    details = current.sort_values("销售额", ascending=False)
    return edv.dashboard(
        edv.kpi(df, value="销售额", label="本期销售额", compare=YOY, link=SALES_LINK),
        edv.kpi(df, value="利润", label="本期利润", compare=YOY, link=SALES_LINK),
        edv.kpi(df, metrics={"利润": "利润", "收入": "销售额"}, expr="利润 / 收入 * 100",
                label="本期利润率", fmt="percent", compare=YOY, link=SALES_LINK),
        edv.kpi(df, metrics={"收入": "销售额", "订单": "订单数"}, expr="收入 / 订单",
                label="本期客单价", fmt="currency", compare=YOY, link=SALES_LINK),
        edv.line(comparable, x="月份", y="销售额", color="年度",
                 title="本期与同期月度走势", link=(SALES_LINK, "in")).unit("万"),
        edv.bar(current, x="大区", y="销售额", color="产品", stack=True,
                drill=["大区", "省份", "城市"], title="本期区域结构", link=SALES_LINK).unit("万"),
        edv.pie(current, names="渠道", values="销售额", donut=True,
                title="本期渠道贡献", link=SALES_LINK),
        edv.geo_map(current, region="省份", value="销售额",
                    title="本期省份分布", link=SALES_LINK),
        edv.table(details, columns=["日期", "大区", "省份", "产品", "渠道", "销售额", "利润"],
                  title="本期明细 · 按销售额降序", limit=20, total=True, index=True,
                  bar="销售额", link=(SALES_LINK, "in"), max_rows=len(details), height=520),
        title="经营驾驶舱 · 合成销售数据",
        desc="2025 年上半年 vs 2024 年同期。点区域或渠道，两期 KPI 按同一条件重算。",
        grid=(4, 4), layout=[[1, 1]] * 4 + [[1, 2]] * 4 + [[1, 4]],
        card_style="card", palette="tableau", hints=True,
    )


if __name__ == "__main__":
    save_page(build(two_year_sales()), "cockpit.html")
