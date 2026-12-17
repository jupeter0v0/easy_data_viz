"""示例：直方图：单条记录的销售额集中在哪。

组距数量影响观感；想对比产品分布，可用同尺度箱线图。

从仓库根目录运行：python -m examples.charts.histogram
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.histogram(df, column="销售额", bins=16, title="记录级销售额分布")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "histogram.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
