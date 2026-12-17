"""示例：甘特图：项目分工和时间重叠。

一条记录一个任务，准备可解析的开始和结束日期。

从仓库根目录运行：python -m examples.charts.gantt
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import pandas as pd
import easy_data_viz as edv


def build():
    plan = pd.DataFrame(
        [("门店需求", "2024-01-03", "2024-01-16", "业务"),
         ("看板开发", "2024-01-15", "2024-02-02", "信息"),
         ("上线验收", "2024-02-02", "2024-02-15", "运营")],
        columns=["任务", "开始", "结束", "部门"],
    )

    figure = edv.gantt(plan, task="任务", start="开始", end="结束", color="部门", title="看板交付计划")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "gantt.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
