"""从仓库根目录运行 python -m examples.operations。"""
from pathlib import Path

import easy_data_viz as edv


def build(theme="light"):
    df = edv.sample_df(rows=1200)
    # 合成逐行预算。填入整月预算时，务必先按行分配，避免重复求和。
    df["预算"] = df["销售额"].mean() * 1.04
    return edv.dashboard(
        edv.kpi(df, value="销售额", label="销售额", target="预算", fmt="compact", height=122),
        edv.kpi(df, value="利润", label="利润", spark="利润", spark_x="月份",
                fmt="compact", accent=1, height=122),
        edv.kpi(df, value="订单数", label="订单数", spark="订单数", spark_x="月份",
                accent=2, height=122),
        edv.bar(df, x="大区", y="销售额", drill=["大区", "省份", "城市"],
                title="区域销售", labels=True, height=252, xtitle="", ytitle=""),
        edv.line(df, x="月份", y="销售额", color="渠道",
                 title="渠道趋势", height=252, xtitle="", ytitle=""),
        edv.pie(df, names="渠道", values="销售额", donut=True, title="渠道构成", height=230),
        edv.progress(df, x="产品", y="销售额", title="产品排名",
                     subtitle="相对当前最高销售额", height=230),
        edv.table(df, columns=["大区", "省份", "渠道", "销售额"], link="ops", index=True,
                  title="业务明细", height=230, bar="销售额"),
        link="ops", crossfilter=True, layout=[3, 2, 3], direction="v",
        card_style="card", theme=theme, title="销售经营概览",
        desc="2024 年度  ·  示例数据     点击大区下钻，再选择渠道或产品查看明细",
    )


if __name__ == "__main__":
    output = Path(__file__).parent / "output" / "operations.html"
    output.parent.mkdir(exist_ok=True)
    print(build().save(str(output)))
