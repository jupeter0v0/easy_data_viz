"""示例：进度环：本月目标达成率。

只有一个实际值和一个目标时，用紧凑的进度环。

从仓库根目录运行：python -m examples.charts.ring_progress
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    figure = edv.ring_progress(78, max=100, label="本月目标达成率")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "ring_progress.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
