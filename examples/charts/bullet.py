"""示例：子弹图：各省对照同一个目标。

一种更紧凑的实际与目标对比；目标在此例中是统一的 10 万元。

从仓库根目录运行：python -m examples.charts.bullet
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.bullet(df, x="省份", actual="销售额", target_value=100_000, title="省份销售进度")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "bullet.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
