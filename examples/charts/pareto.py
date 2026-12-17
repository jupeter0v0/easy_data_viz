"""示例：帕累托图：头部地区贡献多少。

柱子看各省销售额，累计线用来判断份额是否集中。

从仓库根目录运行：python -m examples.charts.pareto
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.pareto(df, x="省份", y="销售额", title="各省销售额贡献与累计占比")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "pareto.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
