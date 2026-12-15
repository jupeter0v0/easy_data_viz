"""示例：城市气泡：按坐标定位订单。

使用库能识别的城市名称，气泡大小读销售额；不是把省区整体填色。

从仓库根目录运行：python -m examples.charts.map_bubble
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.map_bubble(df, region="城市", value="销售额", title="城市销售额气泡")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "map_bubble.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
