"""示例：斜率图：上下半年方向变化。

每个产品在两期各有一个聚合值；线条向上表示该指标升高。

从仓库根目录运行：python -m examples.charts.slope
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    half = df.assign(期间=df["日期"].dt.month.le(6).map({True: "上半年", False: "下半年"}))

    figure = edv.slope(half, x="产品", y="销售额", color="期间", title="产品销售额半年变化")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "slope.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
