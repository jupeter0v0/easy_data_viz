"""示例：桑基图：渠道流向产品。

路径定义相邻的流向层级；边宽代表流量，不能把相邻层的金额再次相加。

从仓库根目录运行：python -m examples.charts.sankey
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import easy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.sankey(df, path=["大区", "渠道", "产品"], value="销售额",
                      title="大区 → 渠道 → 产品的销售流向")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "sankey.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
