"""示例：目标对比：目标值各地区不同。

示例先按地区聚合实际值再补目标，避免把同一个目标随明细行重复加总。

从仓库根目录运行：python -m examples.charts.target
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    regions = df.groupby("大区", as_index=False)["销售额"].sum()
    regions["目标"] = regions["大区"].map({"华北": 220_000, "华东": 260_000,
                                            "华南": 135_000, "西部": 130_000})

    figure = edv.target(regions, x="大区", actual="销售额", target="目标", title="地区销售额及目标")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "target.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
