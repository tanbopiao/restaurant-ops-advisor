"""M2 适配层单测：CSV 解析、聚合、错误收集、外部插槽。"""

import unittest

from restaurant_ops.adapters import csv_adapters, csv_import
from restaurant_ops.adapters.base import (
    DeliveryPlatformAdapter,
    MembershipSaaSAdapter,
    RemotePosAdapter,
    ReviewPlatformAdapter,
)


class TestCsvMenu(unittest.TestCase):
    def test_parse_valid_menu(self):
        rows = [
            {"菜品编号": "D-1", "菜名": "宫保鸡丁", "价格": "38", "辣度": "medium",
             "忌口": "spicy;nut_free", "状态": "active"},
            {"dish_id": "D-2", "name": "清汤面", "price": "18", "spice_level": "none"},
        ]
        dishes, errors = csv_import.parse_menu_csv(rows)
        self.assertEqual(len(dishes), 2)
        self.assertEqual(errors, [])
        self.assertEqual(dishes[0].dietary_tags, ["spicy", "nut_free"])

    def test_bad_row_collected(self):
        rows = [
            {"dish_id": "D-1", "name": "菜", "price": "20", "spice_level": "mega"},
            {"dish_id": "D-2", "name": "面", "price": "15", "spice_level": "none"},
        ]
        dishes, errors = csv_import.parse_menu_csv(rows)
        self.assertEqual(len(dishes), 1)
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].field, "spice_level")


class TestCsvOrders(unittest.TestCase):
    def test_aggregate_same_order(self):
        rows = [
            {"订单编号": "O-1", "门店编号": "S-1", "渠道": "dine_in",
             "单品名称": "米饭", "数量": "2"},
            {"订单编号": "O-1", "门店编号": "S-1", "渠道": "dine_in",
             "单品名称": "汤", "数量": "1", "单品备注": "不要葱"},
        ]
        orders, errors = csv_import.parse_orders_csv(rows)
        self.assertEqual(len(orders), 1)
        self.assertEqual(len(orders[0].items), 2)
        self.assertEqual(errors, [])

    def test_missing_order_id_collected(self):
        rows = [{"门店编号": "S-1", "单品名称": "饭", "数量": "1"}]
        orders, errors = csv_import.parse_orders_csv(rows)
        self.assertEqual(orders, [])
        self.assertEqual(errors[0].field, "order_id")


class TestCsvMembersAndReviews(unittest.TestCase):
    def test_members(self):
        rows = [{"member_id": "M-1", "到访次数": "6", "客单价": "90", "距今天数": "4"}]
        members, errors = csv_import.parse_members_csv(rows)
        self.assertEqual(members[0].visit_count, 6)
        self.assertEqual(errors, [])

    def test_reviews_bool(self):
        rows = [{"review_id": "R-1", "store_id": "S-1", "sentiment": "negative",
                 "是否复发": "是", "content": "等餐太久"}]
        reviews, errors = csv_import.parse_reviews_csv(rows)
        self.assertTrue(reviews[0].repeat_offense)
        self.assertEqual(errors, [])


class TestRemoteSlots(unittest.TestCase):
    def test_pos_slot_not_implemented(self):
        with self.assertRaises(NotImplementedError):
            RemotePosAdapter().fetch_orders()

    def test_other_slots_not_implemented(self):
        with self.assertRaises(NotImplementedError):
            DeliveryPlatformAdapter().fetch_orders()
        with self.assertRaises(NotImplementedError):
            MembershipSaaSAdapter().fetch_members()
        with self.assertRaises(NotImplementedError):
            ReviewPlatformAdapter().fetch_reviews()


class TestCsvAdapterWrappers(unittest.TestCase):
    def test_adapter_exposes_errors(self):
        adapter = csv_adapters.CsvMenuAdapter(
            [{"dish_id": "X", "name": "x", "price": "abc", "spice_level": "none"}]
        )
        dishes = adapter.fetch_menu()
        self.assertEqual(dishes, [])
        self.assertEqual(len(adapter.errors), 1)


if __name__ == "__main__":
    unittest.main()
