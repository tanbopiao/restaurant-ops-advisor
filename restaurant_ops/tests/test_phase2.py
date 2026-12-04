"""二期模块单测：复购分层 / 毛利看板 / 营销内容 / 选址竞争，含 skipped 分支与流水线汇总。"""

import unittest

from restaurant_ops.agents.modules import (
    Context,
    MODULES,
    run_margin_board,
    run_marketing,
    run_retention,
    run_site_competition,
)
from restaurant_ops.agents.narrator import NullNarrator
from restaurant_ops.agents.pipeline import RestaurantOpsPipeline
from restaurant_ops.domain.models import Dish, MemberRecord
from restaurant_ops.mock import demo_data
from restaurant_ops.presentation.demo_pipeline import build_demo_pipeline
from restaurant_ops.rules import marketing, site

N = NullNarrator()


def _dish(dish_id="D1", name="面", price=10.0, cost=4.0):
    return Dish(dish_id=dish_id, name=name, price=price, cost=cost)


def _member(member_id="M-1", visit_count=10, avg_order_value=150.0, days_since_last=3):
    return MemberRecord(member_id=member_id, visit_count=visit_count,
                        avg_order_value=avg_order_value, days_since_last=days_since_last)


class TestRetentionModule(unittest.TestCase):
    def test_segments_and_watchlist(self):
        ctx = Context(members=[
            _member("M-1", 12, 150, 3),      # 高价值，低风险
            _member("M-2", 4, 70, 10),       # 常客，低风险
            _member("M-3", 1, 45, 45),       # 普通，高风险（沉睡低频）→ 预警
            _member("M-4", 0, 0, 90),        # 新客，高风险 → 预警
        ])
        r = run_retention(ctx, N)
        self.assertEqual(r.status, "ok")
        self.assertEqual(r.rule_output["member_count"], 4)
        self.assertEqual(r.rule_output["member_segments"].get("高价值"), 1)
        self.assertEqual(r.rule_output["member_segments"].get("新客"), 1)
        self.assertEqual(r.rule_output["churn_risk_counts"]["中"], 0)
        self.assertEqual(r.rule_output["churn_risk_counts"]["高"], 2)
        self.assertEqual(len(r.rule_output["watchlist"]), 2)

    def test_empty_members_skipped(self):
        r = run_retention(Context(), N)
        self.assertEqual(r.status, "skipped")


class TestMarginBoardModule(unittest.TestCase):
    def test_ranking_sorted_by_margin(self):
        ctx = Context(menu=[_dish("D1", "面", 10, 4), _dish("D2", "汤", 20, 5)])
        r = run_margin_board(ctx, N)
        self.assertEqual(r.status, "ok")
        ranking = r.rule_output["margin_ranking"]
        self.assertEqual(ranking[0]["name"], "汤")   # 毛利率 0.75 > 0.6
        self.assertEqual(r.rule_output["dishes_missing_cost"], 0)

    def test_missing_cost_flagged(self):
        ctx = Context(menu=[_dish("D1", "面", 10, 4), _dish("D2", "汤", 20, 0)])
        r = run_margin_board(ctx, N)
        self.assertEqual(r.status, "ok")
        self.assertEqual(r.rule_output["dishes_missing_cost"], 1)
        self.assertEqual(len(r.rule_output["margin_ranking"]), 1)

    def test_all_zero_cost_skipped(self):
        ctx = Context(menu=[_dish("D1", "面", 10, 0)])
        r = run_margin_board(ctx, N)
        self.assertEqual(r.status, "skipped")
        self.assertTrue(any("无成本数据" in w for w in r.warnings))


class TestMarketingModule(unittest.TestCase):
    def test_briefs_from_segments_and_menu(self):
        ctx = Context(
            menu=[_dish("D1", "面", 10, 4), _dish("D2", "汤", 20, 5)],
            members=[_member("M-1", 12, 150, 3), _member("M-2", 0, 0, 5)],
        )
        r = run_marketing(ctx, N)
        self.assertEqual(r.status, "ok")
        audiences = {b["audience"] for b in r.rule_output["briefs"]}
        self.assertIn("新客", audiences)
        self.assertIn("常客与高价值客", audiences)

    def test_low_freq_and_dietary_briefs(self):
        briefs = marketing.campaign_briefs(
            {}, marketing.low_freq_dishes({"面": 1, "汤": 5}), {"vegetarian": 3})
        goals = [b.goal for b in briefs]
        self.assertTrue(any("低频菜品激活" in g for g in goals))
        self.assertTrue(any("偏好覆盖" in g for g in goals))

    def test_low_freq_threshold(self):
        self.assertEqual(marketing.low_freq_dishes({"面": 1, "汤": 2}), ["面"])

    def test_no_briefs_skipped(self):
        r = run_marketing(Context(), N)
        self.assertEqual(r.status, "skipped")


class TestSiteCompetitionModule(unittest.TestCase):
    def test_score_ok(self):
        ctx = Context(site_facts={"foot_traffic": 350, "competitor_count": 3, "rent_ratio": 0.18})
        r = run_site_competition(ctx, N)
        self.assertEqual(r.status, "ok")
        self.assertEqual(r.rule_output["level"], "优")
        self.assertGreaterEqual(r.rule_output["score"], 75)

    def test_cautious_level(self):
        ctx = Context(site_facts={"foot_traffic": 50, "competitor_count": 8, "rent_ratio": 0.4})
        r = run_site_competition(ctx, N)
        self.assertEqual(r.rule_output["level"], "谨慎")

    def test_no_facts_skipped(self):
        r = run_site_competition(Context(), N)
        self.assertEqual(r.status, "skipped")
        self.assertTrue(any("无选址事实数据" in w for w in r.warnings))

    def test_negative_input_rejected(self):
        with self.assertRaises(ValueError):
            site.site_score(-1, 3, 0.2)
        with self.assertRaises(ValueError):
            site.site_score(300, -1, 0.2)
        with self.assertRaises(ValueError):
            site.site_score(300, 3, -0.1)


class TestPhase2Pipeline(unittest.TestCase):
    def test_demo_pipeline_all_ok(self):
        result = build_demo_pipeline().run()
        self.assertEqual(result.summary["module_total"], 8)
        self.assertEqual(result.summary["ok"], 8)
        self.assertEqual(result.summary["skipped"], 0)
        self.assertEqual(len(result.modules), len(MODULES))

    def test_pipeline_without_site_facts(self):
        pipe = RestaurantOpsPipeline(site_facts=None)
        result = pipe.run()
        site_result = next(m for m in result.modules if m.module == "site_competition")
        self.assertEqual(site_result.status, "skipped")

    def test_demo_data_has_cost_and_site(self):
        for row in demo_data.MENU_ROWS:
            self.assertIn("cost", row)
        self.assertIn("foot_traffic", demo_data.SITE_FACTS)


if __name__ == "__main__":
    unittest.main()
