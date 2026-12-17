"""示例：横向条形图：省份销售排行。

用降序与 Top N 聚焦头部地区，横向排版给地名留空间。

从仓库根目录运行：python -m examples.charts.bar
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.bar(df, x="省份", y="销售额", agg="sum", sort="desc", top_n=8,
                   horizontal=True, labels=True, title="省份销售排行")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "bar.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
