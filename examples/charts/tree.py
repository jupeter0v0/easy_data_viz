"""示例：树图：显示大区和省份的从属关系。

适合看结构与路径；比较份额时用矩形树图或旭日图。

从仓库根目录运行：python -m examples.charts.tree
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.tree(df, path=["大区", "省份"], value="销售额", title="大区下属省份")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "tree.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
