"""毛利与盈亏规则 —— 纯函数，口径可复算。"""

from __future__ import annotations

from dataclasses import dataclass


def gross_margin_ratio(revenue: float, cost: float) -> float:
    if revenue <= 0:
        raise ValueError("revenue 须为正数")
    if cost < 0:
        raise ValueError("cost 不得为负")
    return round((revenue - cost) / revenue, 4)


def break_even_units(fixed_cost: float, unit_price: float, unit_cost: float) -> float:
    """盈亏平衡销量（件）；单位毛利≤0 时返回无穷大（不可靠规模回本）。"""
    unit_margin = unit_price - unit_cost
    if unit_margin <= 0:
        return float("inf")
    return round(fixed_cost / unit_margin, 2)


@dataclass(frozen=True)
class ProfitProjection:
    monthly_profit: float
    break_even_units: float
    sensitivity: float  # 价格每变动 1% 带来的利润变动弹性（近似）


def project_profit(
    revenue: float,
    variable_cost: float,
    fixed_cost: float,
    units: int,
    unit_price: float,
) -> ProfitProjection:
    monthly_profit = round(revenue - variable_cost - fixed_cost, 4)
    be = break_even_units(fixed_cost, unit_price, unit_cost=variable_cost / units if units else 0)
    # 简化弹性：单位毛利对价格的杠杆
    unit_margin = unit_price - (variable_cost / units if units else 0)
    sensitivity = round(unit_price / unit_margin, 4) if unit_margin > 0 else float("inf")
    return ProfitProjection(monthly_profit, be, sensitivity)
