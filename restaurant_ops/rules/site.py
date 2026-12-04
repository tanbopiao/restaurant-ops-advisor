"""选址竞争规则 —— 纯函数，口径可复算；无数据不评分。"""

from __future__ import annotations

from dataclasses import dataclass

# 默认阈值（可配置覆盖）
FOOT_TRAIL_HIGH = 300      # 日均人流（高）
FOOT_TRAIL_LOW = 100       # 日均人流（低）
COMPETITOR_DENSE = 5       # 同类竞品数（密集）
RENT_RATIO_HIGH = 0.25     # 租金/预估营收比（偏高）


@dataclass(frozen=True)
class SiteVerdict:
    level: str            # 优 / 中 / 谨慎
    score: int            # 0~100，规则加权
    basis: list[str]


def site_score(
    foot_traffic: int,
    competitor_count: int,
    rent_ratio: float,
    foot_high: int = FOOT_TRAIL_HIGH,
    foot_low: int = FOOT_TRAIL_LOW,
    competitor_dense: int = COMPETITOR_DENSE,
    rent_high: float = RENT_RATIO_HIGH,
) -> SiteVerdict:
    """人流、竞争密度、租金压力三因子加权评分；输入非法直接抛错。"""
    if foot_traffic < 0:
        raise ValueError("foot_traffic 不得为负")
    if competitor_count < 0:
        raise ValueError("competitor_count 不得为负")
    if rent_ratio < 0:
        raise ValueError("rent_ratio 不得为负")

    basis: list[str] = []
    score = 0

    if foot_traffic >= foot_high:
        score += 45
        basis.append(f"日均人流 {foot_traffic}（≥{foot_high}，充足）")
    elif foot_traffic >= foot_low:
        score += 28
        basis.append(f"日均人流 {foot_traffic}（{foot_low}~{foot_high}，一般）")
    else:
        score += 10
        basis.append(f"日均人流 {foot_traffic}（<{foot_low}，偏低）")

    if competitor_count >= competitor_dense:
        score += 10
        basis.append(f"同类竞品 {competitor_count} 家（≥{competitor_dense}，密集）")
    else:
        score += 30
        basis.append(f"同类竞品 {competitor_count} 家（<{competitor_dense}，可控）")

    if rent_ratio > rent_high:
        score += 10
        basis.append(f"租金/预估营收 {rent_ratio:.0%}（>{rent_high:.0%}，偏高）")
    else:
        score += 25
        basis.append(f"租金/预估营收 {rent_ratio:.0%}（≤{rent_high:.0%}，可承受）")

    level = "优" if score >= 75 else ("中" if score >= 50 else "谨慎")
    return SiteVerdict(level=level, score=score, basis=basis)
