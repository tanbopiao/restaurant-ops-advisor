"""差评预警规则 —— 情绪/复发风险分级（纯函数）。"""

from __future__ import annotations

from dataclasses import dataclass

NEGATIVE_STREAK_HIGH = 3


@dataclass(frozen=True)
class ReviewRisk:
    level: str  # low / medium / high / critical
    rule_basis: list[str]


def classify_review(
    sentiment: str,
    negative_count: int,
    repeat_offense: bool = False,
    streak_high: int = NEGATIVE_STREAK_HIGH,
) -> ReviewRisk:
    basis: list[str] = [f"情绪={sentiment}", f"差评累计={negative_count}"]

    if sentiment == "positive":
        basis.append("正面评价，低风险")
        return ReviewRisk("low", basis)

    if repeat_offense and sentiment == "negative":
        basis.append("同类问题复发，最高优先")
        return ReviewRisk("critical", basis)

    if sentiment == "negative" and negative_count >= streak_high:
        basis.append("差评累计偏高")
        return ReviewRisk("high", basis)

    if sentiment == "negative":
        basis.append("单条负面，需跟进")
        return ReviewRisk("medium", basis)

    basis.append("中性观察")
    return ReviewRisk("medium", basis)
