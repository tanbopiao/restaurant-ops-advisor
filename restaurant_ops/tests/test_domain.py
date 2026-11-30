"""M0 领域模型单测：枚举/校验/状态机/实体。"""

import unittest

from restaurant_ops.domain.models import Dish, Order, OrderItem, ReportMetrics
from restaurant_ops.domain.state_machine import can_transition, transition
from restaurant_ops.domain.validators import DomainValidationError


def _order(state: str = "created") -> Order:
    return Order(
        order_id="O-001",
        store_id="S-1",
        channel="dine_in",
        state=state,
        items=[OrderItem(name="米饭", quantity=2)],
    )


class TestDish(unittest.TestCase):
    def test_valid_dish(self):
        d = Dish(dish_id="D-1", name="宫保鸡丁", price=38.0, spice_level="medium")
        self.assertEqual(d.status, "active")

    def test_bad_spice_rejected(self):
        with self.assertRaises(DomainValidationError):
            Dish(dish_id="D-1", name="辣菜", price=20, spice_level="mega")

    def test_bad_tag_rejected(self):
        with self.assertRaises(DomainValidationError):
            Dish(dish_id="D-1", name="菜", price=20, dietary_tags=["nonexistent_tag"])

    def test_negative_price_rejected(self):
        with self.assertRaises(DomainValidationError):
            Dish(dish_id="D-1", name="菜", price=-1)


class TestOrderStateMachine(unittest.TestCase):
    def test_legal_path(self):
        o = _order()
        for nxt in ("confirmed", "preparing", "ready", "completed"):
            o = o.move_to(nxt)
        self.assertEqual(o.state, "completed")

    def test_illegal_jump_rejected(self):
        o = _order()
        self.assertFalse(can_transition("created", "completed"))
        with self.assertRaises(DomainValidationError):
            transition("created", "completed")

    def test_cancel_from_created(self):
        o = _order().move_to("cancelled")
        self.assertEqual(o.state, "cancelled")

    def test_empty_items_rejected(self):
        with self.assertRaises(DomainValidationError):
            Order(order_id="O-2", store_id="S-1", items=[])

    def test_quantity_min(self):
        with self.assertRaises(DomainValidationError):
            OrderItem(name="饭", quantity=0)


class TestReportMetrics(unittest.TestCase):
    def test_ratio_bounds(self):
        with self.assertRaises(DomainValidationError):
            ReportMetrics(gross_margin=1.5)

    def test_valid_metrics(self):
        m = ReportMetrics(orders_per_day=40, gross_margin=0.62, repeat_rate=0.3)
        self.assertEqual(m.projection_horizon, 6)


if __name__ == "__main__":
    unittest.main()
