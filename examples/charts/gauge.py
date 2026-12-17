"""示例：仪表盘：利润率。

这里传的是 0–30 刻度上的百分数；利润率用总利润除以总销售额，不取逐行比率的平均。

从仓库根目录运行：python -m examples.charts.gauge
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    margin_pct = df["利润"].sum() / df["销售额"].sum() * 100

    figure = edv.gauge(float(margin_pct), label="利润率", max=30, fmt="percent")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "gauge.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
