"""示例：百分比柱图：渠道份额。

每根柱子归一到 100%，比较不同地区的渠道分布。

从仓库根目录运行：python -m examples.charts.bar_pct
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.bar_pct(df, x="大区", y="销售额", color="渠道", title="各大区渠道份额")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "bar_pct.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
