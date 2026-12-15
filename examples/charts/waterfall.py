"""示例：瀑布图：变化从哪里来。

输入的是每个因素的增量（允许负数），最后一项展示这些增量合计。

从仓库根目录运行：python -m examples.charts.waterfall
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import pandas as pd
import eazy_data_viz as edv


def build():
    change = pd.DataFrame({"因素": ["新客", "复购", "退货", "折让"],
                           "净销售额变动": [180_000, 95_000, -30_000, -22_000]})

    figure = edv.waterfall(change, x="因素", y="净销售额变动", sort="none",
                         total=True, title="净销售额变动拆解")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "waterfall.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
