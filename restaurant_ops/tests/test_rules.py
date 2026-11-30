"""M1 规则内核单测：菜单分级/盈亏/复购流失/差评/证据分级。"""

import unittest

from restaurant_ops.rules import evidence, menu_engineering, profit, retention, review


class TestMenuEngineering(unittest.TestCase):
    def test_profit_dish(self):
        v = menu_engineering.classify_dish(price=60, cost=18, sales_rank_pct=0.5)
        self.assertEqual(v.tier, "利润款")
        self.assertAlmostEqual(v.margin_rate, 0.7, places=2)

    def test_traffic_dish(self):
        v = menu_engineering.classify_dish(price=12, cost=9, sales_rank_pct=0.1)
        self.assertEqual(v.tier, "引流款")

    def test_eliminate_dish(self):
        v = menu_engineering.classify_dish(price=10, cost=11, sales_rank_pct=0.8)
        self.assertEqual(v.tier, "淘汰款")

    def test_bad_rank_rejected(self):
        with self.assertRaises(ValueError):
            menu_engineering.classify_dish(20, 10, 1.5)


class TestProfit(unittest.TestCase):
    def test_break_even(self):
        be = profit.break_even_units(fixed_cost=3000, unit_price=40, unit_cost=20)
        self.assertEqual(be, 150.0)

    def test_no_unit_margin(self):
        self.assertEqual(profit.break_even_units(3000, 20, 20), float("inf"))

    def test_projection(self):
        p = profit.project_profit(
            revenue=40000, variable_cost=16000, fixed_cost=8000,
            units=1000, unit_price=40,
        )
        self.assertEqual(p.monthly_profit, 16000.0)


class TestRetention(unittest.TestCase):
    def test_high_value(self):
        s = retention.segment_member(visit_count=12, avg_order_value=150)
        self.assertEqual(s.segment, "高价值")

    def test_regular(self):
        s = retention.segment_member(visit_count=4, avg_order_value=60)
        self.assertEqual(s.segment, "常客")

    def test_churn_high(self):
        self.assertEqual(retention.churn_risk(days_since_last=70, visit_count=1), "高")

    def test_churn_low(self):
        self.assertEqual(retention.churn_risk(days_since_last=5, visit_count=3), "低")


class TestReview(unittest.TestCase):
    def test_critical_repeat_offense(self):
        r = review.classify_review("negative", 2, repeat_offense=True)
        self.assertEqual(r.level, "critical")

    def test_high_streak(self):
        r = review.classify_review("negative", 4)
        self.assertEqual(r.level, "high")

    def test_low_positive(self):
        self.assertEqual(review.classify_review("positive", 0).level, "low")


class TestEvidence(unittest.TestCase):
    def test_grade_a(self):
        v = evidence.grade_evidence(True, 40, 0.95, True)
        self.assertEqual(v.grade, "A")
        self.assertTrue(v.eligible_for_decision)

    def test_grade_c_synthetic(self):
        v = evidence.grade_evidence(True, 20, 0.8, True, is_synthetic=True)
        self.assertEqual(v.grade, "C")
        self.assertFalse(v.eligible_for_decision)

    def test_grade_d_no_source(self):
        v = evidence.grade_evidence(False, 100, 1.0, True)
        self.assertEqual(v.grade, "D")
        self.assertFalse(v.eligible_for_decision)


if __name__ == "__main__":
    unittest.main()
