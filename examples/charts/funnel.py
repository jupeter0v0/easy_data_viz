"""示例：漏斗：商机转化。

阶段要来自同一批业务流转；本例的各阶段本身按数量递减。

从仓库根目录运行：python -m examples.charts.funnel
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import pandas as pd
import easy_data_viz as edv


def build():
    pipeline = pd.DataFrame({"阶段": ["咨询", "报价", "签约", "回款"], "商机数": [1000, 620, 250, 190]})

    figure = edv.funnel(pipeline, names="阶段", values="商机数", title="同一批商机的流转")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "funnel.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
