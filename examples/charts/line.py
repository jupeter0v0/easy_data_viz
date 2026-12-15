"""示例：折线图：各渠道月度走势。

以月份为横轴、销售额为度量，渠道为系列；按时间顺序读变化。

从仓库根目录运行：python -m examples.charts.line
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.line(df, x="月份", y="销售额", color="渠道", title="渠道销售额趋势")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "line.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
