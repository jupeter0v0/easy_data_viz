"""示例：矩形树图：大区里有哪些省份。

块面积代表规模，path 从上级到下级排列。

从仓库根目录运行：python -m examples.charts.treemap
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.treemap(df, path=["大区", "省份"], value="销售额", title="大区与省份销售构成")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "treemap.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
