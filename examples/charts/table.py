"""示例：明细表：给图上的异常核对原始记录。

表按指定列和行数展示；这个示例用数据条标出金额高低。

从仓库根目录运行：python -m examples.charts.table
由 tools/build_gallery.py 生成，请修改 eazy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import eazy_data_viz as edv


def build():
    df = edv.sample_df(rows=720)

    figure = edv.table(df, columns=["日期", "大区", "产品", "销售额"], limit=12,
                     index=True, bar="销售额", max_rows=len(df), title="销售明细（前 12 行）")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "table.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
