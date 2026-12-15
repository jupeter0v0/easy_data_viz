"""示例：金字塔：会员等级人数。

展示有层次的群体规模，不把不同等级误当成漏斗转化步骤。

从仓库根目录运行：python -m examples.charts.pyramid
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import pandas as pd
import eazy_data_viz as edv


def build():
    levels = pd.DataFrame({"等级": ["钻石", "黄金", "白银", "普通"], "会员数": [70, 260, 530, 920]})

    figure = edv.pyramid(levels, names="等级", values="会员数", title="会员等级分布")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "pyramid.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
