"""示例：相关矩阵：多列一起看相关系数。

相关性只作筛查线索，不作为业务因果证据。

从仓库根目录运行：python -m examples.charts.matrix
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.matrix(df, columns=["销售额", "订单数", "利润", "客户数"], title="经营字段相关矩阵")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "matrix.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
