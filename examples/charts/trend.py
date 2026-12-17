"""示例：回归线：销售额和利润相关吗。

只展示数据关联，不能用斜率推出因果。

从仓库根目录运行：python -m examples.charts.trend
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.trend(df, x="销售额", y="利润", color="产品", title="销售额与利润的关系")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "trend.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
