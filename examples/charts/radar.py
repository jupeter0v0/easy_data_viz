"""示例：雷达图：用同一量纲比较渠道。

每根轴都是一种产品的平均销售额；避免把金额和百分比直接放在同一尺度。

从仓库根目录运行：python -m examples.charts.radar
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.radar(df, x="产品", y="销售额", color="渠道", agg="mean", title="渠道产品表现")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "radar.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
