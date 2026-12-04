"""单店合成演示数据集 —— 显式标注 SYNTHETIC，仅用于 M4 演示样机。

红线：本数据为虚构样例，不代表任何真实门店；禁入生产知识库、不进入真实裁决。
"""

from __future__ import annotations

DEMO_META = {
    "synthetic": True,
    "generated_for": "demo_only",
    "store_id": "DEMO-STORE",
    "note": "合成演示数据，禁入生产知识库与真实经营裁决",
}

MENU_ROWS = [
    {"dish_id": "D-1", "name": "宫保鸡丁", "price": "38", "cost": "14", "spice_level": "medium",
     "dietary_tags": "spicy;nut_free", "status": "active"},
    {"dish_id": "D-2", "name": "清汤牛肉面", "price": "26", "cost": "11", "spice_level": "mild", "status": "active"},
    {"dish_id": "D-3", "name": "凉拌黄瓜", "price": "18", "cost": "5", "spice_level": "none",
     "dietary_tags": "vegetarian;nut_free", "status": "active"},
    {"dish_id": "D-4", "name": "麻辣香锅", "price": "52", "cost": "23", "spice_level": "hot",
     "dietary_tags": "spicy", "status": "active"},
    {"dish_id": "D-5", "name": "例汤", "price": "12", "cost": "3", "spice_level": "none",
     "dietary_tags": "vegetarian", "status": "active"},
    {"dish_id": "D-6", "name": "招牌奶茶", "price": "22", "cost": "6", "spice_level": "none",
     "dietary_tags": "dairy_free", "status": "seasonal"},
]

ORDER_ROWS = [
    {"order_id": "O-1", "store_id": "DEMO-STORE", "channel": "dine_in",
     "item_name": "宫保鸡丁", "quantity": "2", "item_notes": "少辣"},
    {"order_id": "O-2", "store_id": "DEMO-STORE", "channel": "dine_in",
     "item_name": "清汤牛肉面", "quantity": "1", "item_notes": "不要葱"},
    {"order_id": "O-3", "store_id": "DEMO-STORE", "channel": "delivery",
     "item_name": "麻辣香锅", "quantity": "1", "item_notes": "多辣"},
    {"order_id": "O-4", "store_id": "DEMO-STORE", "channel": "takeaway",
     "item_name": "凉拌黄瓜", "quantity": "1"},
    {"order_id": "O-5", "store_id": "DEMO-STORE", "channel": "dine_in",
     "item_name": "宫保鸡丁", "quantity": "1"},
    {"order_id": "O-5", "store_id": "DEMO-STORE", "channel": "dine_in",
     "item_name": "例汤", "quantity": "1"},
    {"order_id": "O-6", "store_id": "DEMO-STORE", "channel": "delivery",
     "item_name": "招牌奶茶", "quantity": "2"},
    {"order_id": "O-7", "store_id": "DEMO-STORE", "channel": "group_buy",
     "item_name": "清汤牛肉面", "quantity": "2"},
    {"order_id": "O-7", "store_id": "DEMO-STORE", "channel": "group_buy",
     "item_name": "凉拌黄瓜", "quantity": "1"},
    {"order_id": "O-8", "store_id": "DEMO-STORE", "channel": "dine_in",
     "item_name": "例汤", "quantity": "1"},
]

MEMBER_ROWS = [
    {"member_id": "M-1", "visit_count": "12", "avg_order_value": "150", "days_since_last": "3"},
    {"member_id": "M-2", "visit_count": "4", "avg_order_value": "70", "days_since_last": "10"},
    {"member_id": "M-3", "visit_count": "1", "avg_order_value": "45", "days_since_last": "45"},
    {"member_id": "M-4", "visit_count": "0", "avg_order_value": "0", "days_since_last": "90"},
    {"member_id": "M-5", "visit_count": "6", "avg_order_value": "95", "days_since_last": "6"},
]

SITE_FACTS = {
    "foot_traffic": 350,
    "competitor_count": 3,
    "rent_ratio": 0.18,
}

REVIEW_ROWS = [
    {"review_id": "R-1", "store_id": "DEMO-STORE", "sentiment": "positive", "content": "口味不错，出餐稳定"},
    {"review_id": "R-2", "store_id": "DEMO-STORE", "sentiment": "negative",
     "repeat_offense": "是", "content": "等餐太久，上次也反馈过"},
    {"review_id": "R-3", "store_id": "DEMO-STORE", "sentiment": "neutral", "content": "中规中矩"},
    {"review_id": "R-4", "store_id": "DEMO-STORE", "sentiment": "negative", "content": "分量偏少"},
    {"review_id": "R-5", "store_id": "DEMO-STORE", "sentiment": "positive", "content": "出餐快"},
]
