"""示例：日历热力图：按日找异常。

颜色代表每天的销售总额；没有记录的格子不一定代表销售额为零。

从仓库根目录运行：python -m examples.charts.calendar_chart
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.calendar(df, date="日期", value="销售额", agg="sum", title="每日销售额日历")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "calendar_chart.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
