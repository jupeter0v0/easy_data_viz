"""示例：关系图：渠道共用了哪些城市。

适合读连接关系；用少量边做演示，避免密集成团。

从仓库根目录运行：python -m examples.charts.graph
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import pandas as pd
import easy_data_viz as edv


def build():
    edges = pd.DataFrame({"渠道": ["直销", "直销", "渠道代理", "渠道代理", "线上商城"],
                          "城市": ["北京市", "成都市", "成都市", "广州市", "北京市"],
                          "金额": [40, 35, 29, 22, 18]})

    figure = edv.graph(edges, source="渠道", target="城市", value="金额", title="渠道与城市连接")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "graph.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
