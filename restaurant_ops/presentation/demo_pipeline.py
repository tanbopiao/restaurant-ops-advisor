"""演示样机装配 —— 用合成数据集跑一期流水线（默认关闭叙述层）。"""

from __future__ import annotations

from ..adapters import csv_adapters
from ..agents.pipeline import RestaurantOpsPipeline
from ..mock import demo_data


def build_demo_pipeline(narrator=None) -> RestaurantOpsPipeline:
    menu = csv_adapters.CsvMenuAdapter(demo_data.MENU_ROWS)
    orders = csv_adapters.CsvOrderAdapter(demo_data.ORDER_ROWS)
    members = csv_adapters.CsvMemberAdapter(demo_data.MEMBER_ROWS)
    reviews = csv_adapters.CsvReviewAdapter(demo_data.REVIEW_ROWS)
    # 默认 NullNarrator：规则链路完整，不依赖任何模型输出；可传入叙述层适配器
    return RestaurantOpsPipeline(menu, orders, members, reviews, narrator=narrator,
                                 site_facts=demo_data.SITE_FACTS)
