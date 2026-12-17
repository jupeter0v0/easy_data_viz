"""示例：箱线图：不同产品的销售额离散度。

对照中位数、四分位区间和异常点，不只比较平均值。

从仓库根目录运行：python -m examples.charts.box
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.box(df, x="产品", y="销售额", title="按产品比较销售额分布")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "box.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
