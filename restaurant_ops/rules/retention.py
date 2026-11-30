"""复购分层与流失预警规则 —— 纯函数。"""

from __future__ import annotations

from dataclasses import dataclass

# 默认阈值（可配置覆盖）
VISIT_VIP = 8
VISIT_REGULAR = 3
AVG_ORDER_VIP = 120.0
DAYS_DORMANT = 30
DAYS_LOST = 60


@dataclass(frozen=True)
class MemberSegment:
    segment: str
    rule_basis: list[str]


def segment_member(
    visit_count: int,
    avg_order_value: float,
    visit_vip: int = VISIT_VIP,
    visit_regular: int = VISIT_REGULAR,
    avg_order_vip: float = AVG_ORDER_VIP,
) -> MemberSegment:
    basis: list[str] = [f"到访{visit_count}次", f"客单价{avg_order_value}"]
    if visit_count >= visit_vip and avg_order_value >= avg_order_vip:
        basis.append("高频高客单")
        return MemberSegment("高价值", basis)
    if visit_count >= visit_regular:
        basis.append("有稳定复购")
        return MemberSegment("常客", basis)
    if visit_count == 0:
        basis.append("无复购记录")
        return MemberSegment("新客", basis)
    basis.append("频次偏低")
    return MemberSegment("普通", basis)


def churn_risk(
    days_since_last: int,
    visit_count: int,
    days_dormant: int = DAYS_DORMANT,
    days_lost: int = DAYS_LOST,
) -> str:
    """返回 低 / 中 / 高 流失风险等级。"""
    if days_since_last >= days_lost:
        return "高"
    if days_since_last >= days_dormant and visit_count <= 2:
        return "高"
    if days_since_last >= days_dormant:
        return "中"
    return "低"
