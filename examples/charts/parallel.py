"""示例：平行坐标：多个度量同时比较。

先按大区求均值，避免每条明细都画成线；不同轴的量纲可以不同。

从仓库根目录运行：python -m examples.charts.parallel
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    regions = df.groupby("大区", as_index=False)[["销售额", "利润", "订单数"]].mean()

    figure = edv.parallel(regions, dims=["销售额", "利润", "订单数"], color="大区",
                        title="各大区平均表现")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "parallel.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
