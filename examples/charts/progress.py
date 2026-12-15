"""示例：进度条列表：地区共用目标。

每个大区对应一个实际值，横向统一对照 25 万元的目标。

从仓库根目录运行：python -m examples.charts.progress
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.progress(df, x="大区", y="销售额", max=250_000, title="大区销售目标达成")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "progress.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
