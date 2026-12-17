"""示例：词云：关键词出现频次。

传入已经提取的关键词与频次；词云不会替你分词或判断文本含义。

从仓库根目录运行：python -m examples.charts.wordcloud
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

import pandas as pd
import easy_data_viz as edv


def build():
    words = pd.DataFrame({"关键词": ["配送", "库存", "交期", "包装", "发票", "结算", "价格", "客服", "质量"],
                          "频次": [40, 33, 24, 20, 17, 15, 13, 10, 8]})

    figure = edv.wordcloud(words, names="关键词", values="频次", title="服务反馈关键词")
    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "wordcloud.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
