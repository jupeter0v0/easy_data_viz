"""示例：玫瑰图：渠道规模对比。

用扇区半径突出规模差异；如果重点是精确比较，优先使用条形图。

从仓库根目录运行：python -m examples.charts.rose
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.rose(df, names="渠道", values="销售额", title="渠道销售规模")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "rose.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
