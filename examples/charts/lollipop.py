"""示例：棒棒糖图：轻量产品对比。

用圆点位置比较同一个度量，适合少量产品。

从仓库根目录运行：python -m examples.charts.lollipop
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.lollipop(df, x="产品", y="销售额", title="产品销售额对比")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "lollipop.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
