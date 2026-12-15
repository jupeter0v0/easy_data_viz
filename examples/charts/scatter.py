"""示例：气泡散点：销售额、利润和订单数。

横轴看销售额，纵轴看利润，点大小看订单数，颜色识别产品。

从仓库根目录运行：python -m examples.charts.scatter
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.scatter(df, x="销售额", y="利润", size="订单数", color="产品",
                       title="每条记录的销售额与利润")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "scatter.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
