"""示例：主题河流：产品贡献随时间变化。

看多个非负系列的整体形态；准确比较具体数值更适合折线图。

从仓库根目录运行：python -m examples.charts.theme_river
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.theme_river(df, x="月份", color="产品", value="销售额", title="产品贡献变迁")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "theme_river.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
