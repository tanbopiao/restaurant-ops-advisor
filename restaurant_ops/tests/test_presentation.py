"""M4 演示样机单测：合成数据跑通流水线 + HTML 面板渲染。"""

import unittest

from restaurant_ops.mock import demo_data
from restaurant_ops.presentation.demo_pipeline import build_demo_pipeline
from restaurant_ops.presentation.html_report import render_html


class TestDemoPipeline(unittest.TestCase):
    def setUp(self):
        self.result = build_demo_pipeline().run()

    def test_phase_one_modules_ok(self):
        by = {m.module: m for m in self.result.modules}
        for name in ("menu_diagnostics", "order_advice", "daily_report", "review_alert"):
            self.assertEqual(by[name].status, "ok", name)
        self.assertEqual(by["site_competition"].status, "skipped")

    def test_review_alert_flags_critical(self):
        by = {m.module: m for m in self.result.modules}
        alerts = by["review_alert"].rule_output["alerts"]
        self.assertTrue(any(a["level"] == "critical" for a in alerts))

    def test_html_rendered(self):
        html = render_html(self.result, demo_data.DEMO_META)
        self.assertIn("SYNTHETIC", html)
        self.assertIn("等餐太久", html)
        # 自包含：不得引用外部脚本/样式资源
        self.assertNotIn("<script src=", html)
        self.assertNotIn("<link rel=", html)


if __name__ == "__main__":
    unittest.main()
