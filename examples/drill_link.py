"""演示方向：区域下钻；趋势、渠道与 KPI 响应；表格单向接收。"""

from _demo import edv, save_page


def build(df):
    group = "scope"
    return edv.dashboard(
        edv.bar(df, x="大区", y="销售额", drill=["大区", "省份", "城市"],
                link=group, title="从大区逐级下钻"),
        edv.line(df, x="月份", y="销售额", color="渠道",
                 link=group, title="筛选范围内的月度走势"),
        edv.pie(df, names="渠道", values="销售额", link=group,
                donut=True, title="按渠道筛选"),
        edv.kpi(df, value="销售额", label="筛选范围内销售额", link=group),
        edv.table(df, columns=["月份", "大区", "省份", "城市", "渠道", "销售额"],
                  link=(group, "in"), limit=12, title="明细只接收筛选", max_rows=len(df)),
        grid=(3, 2), layout=[[1, 1]] * 4 + [[1, 2]],
        title="下钻和联动",
        desc="点大区进入下一级并筛选同组图。用面包屑回到上级，用重置联动清空跨图筛选。",
        card_style="card", hints=True,
    )


if __name__ == "__main__":
    save_page(build(edv.sample_df()), "drill_link.html")
