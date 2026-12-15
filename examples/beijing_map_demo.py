"""北京区级经营示例：离线填色、区级筛选和明细，不使用外部地图服务。"""

from _demo import edv, pd, save_page

DATA = [
    ("东城区", 52.0, 1820, 9),
    ("西城区", 68.0, 2240, 11),
    ("朝阳区", 128.0, 4360, 26),
    ("丰台区", 61.0, 2050, 12),
    ("石景山区", 33.0, 1120, 7),
    ("海淀区", 142.0, 4980, 28),
    ("门头沟区", 24.0, 760, 5),
    ("房山区", 47.0, 1480, 8),
    ("通州区", 58.0, 1930, 10),
    ("顺义区", 66.0, 2100, 11),
    ("昌平区", 74.0, 2560, 14),
    ("大兴区", 63.0, 2170, 12),
    ("怀柔区", 26.0, 820, 5),
    ("平谷区", 22.0, 690, 4),
    ("密云区", 25.0, 800, 5),
    ("延庆区", 18.0, 560, 3),
]


def build():
    df = pd.DataFrame(DATA, columns=["区", "销售额（万元）", "订单数", "门店数"])
    # 两张不同口径的地图共享区名。点一个区，按同一维度过滤。
    return edv.dashboard(
        edv.beijing_map(df, region="区", value="销售额（万元）", link="bj",
                        title="销售规模", labels=True, height=440),
        edv.geo_map(df, region="区", value="订单数", map="beijing", link="bj",
                    title="订单规模", labels=True, height=440),
        edv.table(df, columns=list(df.columns), total=True, bar="销售额（万元）",
                  title="逐区核对 · 合成数据", link=("bj", "in"), height=440),
        grid=(2, 2), layout=[[1, 1], [1, 1], [1, 2]],
        title="北京各区销售对比",
        desc="销售额单位：万元。地图接受「朝阳」和「朝阳区」等写法。",
        card_style="card",
    )


if __name__ == "__main__":
    save_page(build(), "beijing_map_demo.html")
