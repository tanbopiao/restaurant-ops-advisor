"""菜单工程规则 —— 毛利测算与菜品分级（纯函数）。

分级阈值为参数，可由门店配置覆盖；规则依据随结果返回，可机检复算。
"""

from __future__ import annotations

from dataclasses import dataclass

# 默认阈值（可配置覆盖）
DEFAULT_MARGIN_PROFIT = 0.50   # 毛利率≥此值归利润款
DEFAULT_MARGIN_LOSS = 0.0      # 毛利率≤此值归淘汰款
DEFAULT_RANK_HOT = 0.30        # 销量分位≤此值视为畅销
DEFAULT_MARGIN_TRAFFIC = 0.30  # 畅销且毛利率低于此值归引流款


@dataclass(frozen=True)
class DishVerdict:
    margin_amount: float
    margin_rate: float
    tier: str
    rule_basis: list[str]


def dish_margin(price: float, cost: float) -> tuple[float, float]:
    if price <= 0:
        raise ValueError("price 须为正数")
    if cost < 0:
        raise ValueError("cost 不得为负")
    margin_amount = round(price - cost, 4)
    margin_rate = round(margin_amount / price, 4)
    return margin_amount, margin_rate


def classify_dish(
    price: float,
    cost: float,
    sales_rank_pct: float,
    margin_profit: float = DEFAULT_MARGIN_PROFIT,
    margin_loss: float = DEFAULT_MARGIN_LOSS,
    rank_hot: float = DEFAULT_RANK_HOT,
    margin_traffic: float = DEFAULT_MARGIN_TRAFFIC,
) -> DishVerdict:
    """sales_rank_pct：0~1，越小越畅销。"""
    if not (0.0 <= sales_rank_pct <= 1.0):
        raise ValueError("sales_rank_pct 须在 0~1")
    margin_amount, margin_rate = dish_margin(price, cost)
    basis: list[str] = [f"毛利率={margin_rate:.2%}"]

    if margin_rate <= margin_loss:
        basis.append("毛利为负或持平，归淘汰款")
        return DishVerdict(margin_amount, margin_rate, "淘汰款", basis)

    hot = sales_rank_pct <= rank_hot
    if hot and margin_rate < margin_traffic:
        basis.append("畅销且低毛利，归引流款")
        tier = "引流款"
    elif margin_rate >= margin_profit:
        basis.append("高毛利，归利润款")
        tier = "利润款"
    else:
        basis.append("销量/毛利居中，归搭配款")
        tier = "搭配款"

    return DishVerdict(margin_amount, margin_rate, tier, basis)
