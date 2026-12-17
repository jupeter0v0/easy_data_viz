"""示例：瓦片图：给销售额排一张色卡。

在紧凑视图里用色深区分地区规模，具体值看标签。

从仓库根目录运行：python -m examples.charts.tile
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.tile(df, names="省份", values="销售额", top_n=8, title="省份销售瓦片")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "tile.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
