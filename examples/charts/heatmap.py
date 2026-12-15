"""示例：热力图：哪个大区在哪个月突出。

色深表示大区和月份交叉后的销售额；保留相同色阶后再对比。

从仓库根目录运行：python -m examples.charts.heatmap
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.heatmap(df, x="月份", y="大区", value="销售额", agg="sum",
                       title="月份 × 大区销售额")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "heatmap.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
