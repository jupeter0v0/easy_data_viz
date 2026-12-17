"""场景示例的共用入口：使用本仓库源码与可复现的示例数据。"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

import easy_data_viz as edv

OUT = HERE / "output"
YOY = {"年度": ["2025年", "2024年"], "period": "月份", "base_label": "2024年同期"}
SALES_LINK = "sales"


def two_year_sales() -> pd.DataFrame:
    """2024 全年 + 2025 上半年；2025 年不同大区的增长不同，方便验证联动。"""
    previous = edv.sample_df().assign(年度="2024年")
    current = previous.loc[previous["日期"].dt.month <= 6].copy()
    current["日期"] += pd.DateOffset(years=1)
    current["年度"] = "2025年"
    factor = current["大区"].map({"华东": 1.16, "华北": 1.05, "华南": 0.96, "西部": 1.22})
    current["销售额"] = (current["销售额"] * factor).round(2)
    current["利润"] = (current["利润"] * factor * 1.02).round(2)
    return pd.concat([previous, current], ignore_index=True)


def save_page(page, name: str) -> Path:
    OUT.mkdir(exist_ok=True)
    path = OUT / name
    page.save(str(path), inline=True)
    print(f"已生成：{path}")
    return path
