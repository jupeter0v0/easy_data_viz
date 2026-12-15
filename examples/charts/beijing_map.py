"""示例：北京地图：城区订单量。

区级数据使用 beijing_map；省市级图与区级图不要混用。

从仓库根目录运行：python -m examples.charts.beijing_map
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import pandas as pd
import eazy_data_viz as edv


def build():
    districts = pd.DataFrame({"区": ["朝阳区", "海淀区", "西城区", "东城区", "丰台区"],
                              "订单": [510, 420, 230, 160, 300]})

    figure = edv.beijing_map(districts, region="区", value="订单", title="北京各区订单量")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "beijing_map.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
