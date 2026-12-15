"""两步上手：保存单张图，再把图和 KPI 放进一个可联动的看板。"""

import argparse
import webbrowser

from _demo import edv, save_page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open", action="store_true", help="生成后在浏览器打开看板")
    args = parser.parse_args()
    df = edv.sample_df()

    chart = edv.bar(df, x="大区", y="销售额", title="各大区销售额")
    save_page(chart, "01_single_chart.html")

    # 只有同一个看板中的同名 link 才会彼此联动。点某个大区，KPI 和趋势更新。
    board = edv.dashboard(
        edv.kpi(df, value="销售额", label="当前筛选销售额", link="sales"),
        edv.line(df, x="月份", y="销售额", link="sales", title="月度销售趋势"),
        edv.bar(df, x="大区", y="销售额", link="sales", title="点击大区筛选"),
        cols=2, title="销售速览", card_style="card",
    )
    path = save_page(board, "02_cockpit.html")
    if args.open:
        webbrowser.open(path.as_uri())


if __name__ == "__main__":
    main()
