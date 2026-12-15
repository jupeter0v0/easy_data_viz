"""示例：中国地图：各省销售额填色。

省份名称要能匹配地图；没有数据的行政区不要按 0 解读。

从仓库根目录运行：python -m examples.charts.geo_map
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.geo_map(df, region="省份", value="销售额", map="china", title="省份销售分布")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "geo_map.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
