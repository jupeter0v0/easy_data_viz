"""示例：销售额与目标。

主数值看销售额合计，进度看实际除以目标；目标与销售额必须同单位。

从仓库根目录运行：python -m examples.charts.kpi
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.kpi(df, value="销售额", agg="sum", label="销售额",
                   target=850_000, fmt="compact", spark="销售额", spark_x="月份")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "kpi.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
