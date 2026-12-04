"""业务模块编排 —— 一期四模块与二期四模块均可跑（共 8 模块）。

每个模块：规则层出结构化结论与证据等级 → 叙述层（可关闭）只补文字，不回写规则分。
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field

from ..domain.models import Dish, MemberRecord, Order, ReviewRecord
from ..rules import evidence, marketing, profit, retention, review, site
from .narrator import Narrator, NullNarrator
from .result import ModuleResult


@dataclass
class Context:
    menu: list[Dish] = field(default_factory=list)
    orders: list[Order] = field(default_factory=list)
    members: list[MemberRecord] = field(default_factory=list)
    reviews: list[ReviewRecord] = field(default_factory=list)
    site_facts: dict | None = None


def _evidence(sample_size: int, coverage: float, synthetic: bool = False) -> evidence.EvidenceVerdict:
    return evidence.grade_evidence(
        has_source=True,
        sample_size=sample_size,
        field_coverage=coverage,
        params_traceable=True,
        is_synthetic=synthetic,
    )


def _speak(narrator: Narrator, module_name: str, rule_output: dict) -> str:
    """向叙述层传深拷贝只读快照；叙述层回写不影响规则输出。"""
    return narrator.narrate(module_name, copy.deepcopy(rule_output))


# ---- 一期模块 ----


def run_menu_diagnostics(ctx: Context, narrator: Narrator) -> ModuleResult:
    """M1 菜单工程：菜品清单 + 订单频次；缺成本数据时不跑毛利分级。"""
    freq: dict[str, int] = {}
    for o in ctx.orders:
        for it in o.items:
            freq[it.name] = freq.get(it.name, 0) + it.quantity
    dishes = [
        {"dish_id": d.dish_id, "name": d.name, "price": d.price,
         "spice_level": d.spice_level, "status": d.status,
         "ordered_qty": freq.get(d.name, 0)}
        for d in ctx.menu
    ]
    warnings: list[str] = []
    if not any(d.price for d in ctx.menu):
        warnings.append("缺成本价，毛利分级未执行")
    verdict = _evidence(len(dishes), 0.8)
    rule_output = {"dish_count": len(dishes), "dishes": dishes, "warnings": warnings}
    return ModuleResult(
        module="menu_diagnostics",
        status="ok" if dishes else "skipped",
        rule_output=rule_output,
        evidence=verdict.grade,
        narration=_speak(narrator, "menu_diagnostics", rule_output),
        warnings=warnings,
    )


def run_order_advice(ctx: Context, narrator: Narrator) -> ModuleResult:
    """M2 点餐话术：订单结构与忌口/备注要点（规则口径，不生成对外承诺）。"""
    dietary: dict[str, int] = {}
    notes: list[str] = []
    for o in ctx.orders:
        for it in o.items:
            if it.notes:
                notes.append(it.notes)
    for d in ctx.menu:
        for tag in d.dietary_tags:
            dietary[tag] = dietary.get(tag, 0) + 1
    rule_output = {
        "order_count": len(ctx.orders),
        "dietary_tags": dietary,
        "note_count": len(notes),
        "notes_sample": notes[:5],
    }
    verdict = _evidence(len(ctx.orders), 0.8)
    return ModuleResult(
        module="order_advice",
        status="ok" if ctx.orders else "skipped",
        rule_output=rule_output,
        evidence=verdict.grade,
        narration=_speak(narrator, "order_advice", rule_output),
    )


def run_daily_report(ctx: Context, narrator: Narrator) -> ModuleResult:
    """日报：订单/会员/差评/分层计数聚合。"""
    segments: dict[str, int] = {}
    for m in ctx.members:
        seg = retention.segment_member(m.visit_count, m.avg_order_value).segment
        segments[seg] = segments.get(seg, 0) + 1
    negatives = [r for r in ctx.reviews if r.sentiment == "negative"]
    rule_output = {
        "orders": len(ctx.orders),
        "members": len(ctx.members),
        "negative_reviews": len(negatives),
        "member_segments": segments,
    }
    verdict = _evidence(max(len(ctx.orders), len(ctx.members), 1), 0.8)
    return ModuleResult(
        module="daily_report",
        status="ok",
        rule_output=rule_output,
        evidence=verdict.grade,
        narration=_speak(narrator, "daily_report", rule_output),
    )


def run_review_alert(ctx: Context, narrator: Narrator) -> ModuleResult:
    """M3 差评预警：逐条分级，汇总 critical/high。"""
    alerts: list[dict] = []
    for r in ctx.reviews:
        risk = review.classify_review(r.sentiment, 1 if r.sentiment == "negative" else 0, r.repeat_offense)
        if risk.level in ("critical", "high"):
            alerts.append({
                "review_id": r.review_id, "store_id": r.store_id,
                "level": risk.level, "repeat_offense": r.repeat_offense,
                "content": r.content[:120],
            })
    rule_output = {"alert_count": len(alerts), "alerts": alerts}
    verdict = _evidence(len(ctx.reviews), 0.8)
    return ModuleResult(
        module="review_alert",
        status="ok" if ctx.reviews else "skipped",
        rule_output=rule_output,
        evidence=verdict.grade,
        narration=_speak(narrator, "review_alert", rule_output),
    )


# ---- 二期模块 ----


def run_retention(ctx: Context, narrator: Narrator) -> ModuleResult:
    """M5 复购分层：全会员分层统计 + 逐人流失风险评级。"""
    segments: dict[str, int] = {}
    risks: dict[str, int] = {"低": 0, "中": 0, "高": 0}
    watchlist: list[dict] = []
    for m in ctx.members:
        seg = retention.segment_member(m.visit_count, m.avg_order_value).segment
        segments[seg] = segments.get(seg, 0) + 1
        level = retention.churn_risk(m.days_since_last, m.visit_count)
        risks[level] = risks.get(level, 0) + 1
        if level in ("中", "高"):
            watchlist.append({
                "member_id": m.member_id, "segment": seg,
                "churn_risk": level, "days_since_last": m.days_since_last,
            })
    rule_output = {
        "member_count": len(ctx.members),
        "member_segments": segments,
        "churn_risk_counts": risks,
        "watchlist": watchlist,
    }
    verdict = _evidence(len(ctx.members), 0.8)
    status = "ok" if ctx.members else "skipped"
    return ModuleResult(
        module="retention",
        status=status,
        rule_output=rule_output,
        evidence=verdict.grade,
        narration=_speak(narrator, "retention", rule_output) if status == "ok" else "",
    )


def run_margin_board(ctx: Context, narrator: Narrator) -> ModuleResult:
    """M6 毛利看板：有成本数据的菜品按毛利率排序；全无成本则跳过。"""
    warnings: list[str] = []
    rows: list[dict] = []
    for d in ctx.menu:
        if d.cost > 0:
            ratio = profit.gross_margin_ratio(d.price, d.cost)
            rows.append({
                "dish_id": d.dish_id, "name": d.name,
                "price": d.price, "cost": d.cost,
                "gross_margin_ratio": ratio,
            })
    rows.sort(key=lambda r: r["gross_margin_ratio"], reverse=True)
    if not rows:
        warnings.append("无成本数据，毛利看板未执行")
    rule_output = {
        "dish_count_with_cost": len(rows),
        "dishes_missing_cost": len(ctx.menu) - len(rows),
        "margin_ranking": rows,
        "warnings": warnings,
    }
    verdict = _evidence(len(rows), 0.8)
    status = "ok" if rows else "skipped"
    return ModuleResult(
        module="margin_board",
        status=status,
        rule_output=rule_output,
        evidence=verdict.grade,
        narration=_speak(narrator, "margin_board", rule_output) if status == "ok" else "",
        warnings=warnings,
    )


def run_marketing(ctx: Context, narrator: Narrator) -> ModuleResult:
    """M7 营销内容：按客群分层/低频菜品/忌口标签产出活动要件（不生成对外承诺）。"""
    freq: dict[str, int] = {}
    for o in ctx.orders:
        for it in o.items:
            freq[it.name] = freq.get(it.name, 0) + it.quantity
    dietary: dict[str, int] = {}
    for d in ctx.menu:
        for tag in d.dietary_tags:
            dietary[tag] = dietary.get(tag, 0) + 1
    segments: dict[str, int] = {}
    for m in ctx.members:
        seg = retention.segment_member(m.visit_count, m.avg_order_value).segment
        segments[seg] = segments.get(seg, 0) + 1
    briefs = marketing.campaign_briefs(
        segments, marketing.low_freq_dishes(freq), dietary)
    rule_output = {
        "brief_count": len(briefs),
        "briefs": [b.__dict__ for b in briefs],
    }
    verdict = _evidence(max(len(ctx.orders), len(ctx.members), 1), 0.8)
    status = "ok" if briefs else "skipped"
    return ModuleResult(
        module="marketing_content",
        status=status,
        rule_output=rule_output,
        evidence=verdict.grade,
        narration=_speak(narrator, "marketing_content", rule_output) if status == "ok" else "",
    )


def run_site_competition(ctx: Context, narrator: Narrator) -> ModuleResult:
    """M8 选址竞争：人流/竞争密度/租金三因子评分；无数据跳过。"""
    warnings: list[str] = []
    if not ctx.site_facts:
        warnings.append("无选址事实数据，选址竞争未执行")
        rule_output = {"note": "缺少 site_facts（人流/竞品数/租金比）"}
        verdict = _evidence(0, 0.0)
        return ModuleResult(
            module="site_competition",
            status="skipped",
            rule_output=rule_output,
            evidence=verdict.grade,
            narration="",
            warnings=warnings,
        )
    v = site.site_score(
        foot_traffic=int(ctx.site_facts["foot_traffic"]),
        competitor_count=int(ctx.site_facts["competitor_count"]),
        rent_ratio=float(ctx.site_facts["rent_ratio"]),
    )
    rule_output = {"level": v.level, "score": v.score, "basis": v.basis}
    verdict = _evidence(1, 1.0)
    return ModuleResult(
        module="site_competition",
        status="ok",
        rule_output=rule_output,
        evidence=verdict.grade,
        narration=_speak(narrator, "site_competition", rule_output),
    )


MODULES = [
    run_menu_diagnostics,
    run_order_advice,
    run_daily_report,
    run_review_alert,
    run_retention,
    run_margin_board,
    run_marketing,
    run_site_competition,
]
