"""示例：排名变化图：各产品每月第几名。

只比较排名，不能把名次差解释成销售额差；查看差额请配趋势图。

从仓库根目录运行：python -m examples.charts.bump
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.bump(df, x="月份", y="订单数", group="产品", title="产品月度订单排名")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "bump.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
