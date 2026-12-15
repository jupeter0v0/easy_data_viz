"""固定数据和分类顺序，只改变图表配色和页面主题。"""

import argparse

from _demo import edv, save_page


def build(df, theme):
    charts = []
    for name in edv.palette.names():
        info = edv.palette.get(name)
        charts.append(
            edv.bar(df, x="月份", y="销售额", color="产品", stack=True,
                    title=info["label"], subtitle=info["desc"], height=275).palette(name)
        )
    return edv.dashboard(
        *charts, cols=2, title="配色对比 · 同一份月度销售数据",
        desc="每张图用自己的配色；通过页面菜单切换主题，注意深色背景下相邻色的区分度。",
        theme=theme, card_style="card",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theme", choices=("light", "dark"), default="light")
    args = parser.parse_args()
    filename = "palettes.html" if args.theme == "light" else "palettes_dark.html"
    save_page(build(edv.sample_df(), args.theme), filename)


if __name__ == "__main__":
    main()
