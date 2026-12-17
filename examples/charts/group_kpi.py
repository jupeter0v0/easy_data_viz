"""示例：并排看各大区销售额。

把同一个口径按大区聚合为一组卡片，适合一眼比较少量类目。

从仓库根目录运行：python -m examples.charts.group_kpi
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.group_kpi(df, names="大区", values="销售额", agg="sum", title="各大区销售额")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "group_kpi.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
