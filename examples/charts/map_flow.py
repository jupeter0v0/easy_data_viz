"""示例：城市飞线：看发货地到收货地。

起点和终点应在同一地图；重复路线的件数在此例按 sum 聚合。

从仓库根目录运行：python -m examples.charts.map_flow
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import pandas as pd
import eazy_data_viz as edv


def build():
    shipments = pd.DataFrame({
        "发货地": ["北京市", "北京市", "北京市", "广州市", "上海市"],
        "收货地": ["上海市", "上海市", "广州市", "成都市", "杭州市"],
        "件数": [110, 30, 75, 120, 45],
    })

    figure = edv.map_flow(shipments, source="发货地", target="收货地", value="件数",
                        agg="sum", title="发货地 → 收货地")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "map_flow.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
