"""示例：象形柱：用重复图形强调规模。

可用于展示性报表；需要精确读数时，保留数据标签或用普通柱图。

从仓库根目录运行：python -m examples.charts.pictorial
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.pictorial(df, x="大区", y="订单数", symbol="rect", title="按大区看订单量")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "pictorial.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
