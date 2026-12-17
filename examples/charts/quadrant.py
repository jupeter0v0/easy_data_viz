"""示例：四象限：按城市比较规模和利润率。

先按城市汇总计算利润率再分区；图的分区线不自动代表企业目标。

从仓库根目录运行：python -m examples.charts.quadrant
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    cities = df.groupby(["城市", "大区"], as_index=False)[["销售额", "利润"]].sum()
    cities["利润率（%）"] = cities["利润"] / cities["销售额"] * 100

    figure = edv.quadrant(cities, x="销售额", y="利润率（%）", color="大区",
                        title="各城市销售规模与利润率")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "quadrant.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
