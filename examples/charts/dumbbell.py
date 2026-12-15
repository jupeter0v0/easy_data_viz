"""示例：哑铃图：实际离目标多远。

一行一地区，两列相同单位；线段代表实际和目标的差距。

从仓库根目录运行：python -m examples.charts.dumbbell
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    regions = df.groupby("大区", as_index=False)["销售额"].sum()
    regions["目标"] = regions["大区"].map({"华北": 220_000, "华东": 260_000,
                                            "华南": 135_000, "西部": 130_000})

    figure = edv.dumbbell(regions, x="大区", y1="销售额", y2="目标",
                        series_names=["实际", "目标"], title="实际与目标的差距")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "dumbbell.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
