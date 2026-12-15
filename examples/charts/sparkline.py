"""示例：迷你折线：逐渠道观察变化。

每个渠道一小段走势，快速看上升、下降和拐点。

从仓库根目录运行：python -m examples.charts.sparkline
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.sparkline(df, x="月份", y="销售额", group="渠道", title="各渠道月度走势")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "sparkline.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
