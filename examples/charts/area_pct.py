"""示例：百分比面积图：产品结构变化。

每个月合计 100%，适合看结构迁移；看绝对规模请另配折线图。

从仓库根目录运行：python -m examples.charts.area_pct
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.area_pct(df, x="月份", y="销售额", color="产品", title="各月产品销售额占比")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "area_pct.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
