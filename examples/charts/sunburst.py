"""示例：旭日图：从区域看到产品。

圆心到外圈依次对应路径上的层级；类目太多时先缩小范围。

从仓库根目录运行：python -m examples.charts.sunburst
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.sunburst(df, path=["大区", "渠道", "产品"], value="销售额",
                        title="大区 → 渠道 → 产品")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "sunburst.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
