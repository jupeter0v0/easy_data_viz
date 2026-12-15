"""示例：面积图：月度订单数。

突出随时间变化的规模，单系列更容易阅读。

从仓库根目录运行：python -m examples.charts.area
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.area(df, x="月份", y="订单数", title="各月订单数")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "area.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
