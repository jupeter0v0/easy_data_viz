"""示例：组合图：同时看销售额和利润。

两类指标共用月份轴；阅读前先核对轴的单位和刻度。

从仓库根目录运行：python -m examples.charts.combo
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.combo(df, x="月份", bar="销售额", line="利润", title="月销售额与利润")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "combo.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
