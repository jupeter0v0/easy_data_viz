"""示例：环形图：少量产品各占多少。

用于非负、互斥且可加总的类别；近似份额用横条更容易比。

从仓库根目录运行：python -m examples.charts.pie
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.pie(df, names="产品", values="销售额", donut=True, title="产品销售额构成")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "pie.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
