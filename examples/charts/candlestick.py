"""示例：K 线：每日开、高、低、收。

需要一行一个交易日，并提供同一计价单位的四个价格字段。

从仓库根目录运行：python -m examples.charts.candlestick
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import pandas as pd
import easy_data_viz as edv


def build():
    prices = pd.DataFrame(
        [("2024-01-02", 102, 108, 99, 107), ("2024-01-03", 108, 111, 101, 103),
         ("2024-01-04", 103, 106, 100, 105), ("2024-01-05", 105, 112, 104, 110)],
        columns=["日期", "开盘", "最高", "最低", "收盘"],
    )

    figure = edv.candlestick(prices, date="日期", open="开盘", high="最高", low="最低", close="收盘",
                           title="示例行情 OHLC")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "candlestick.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
