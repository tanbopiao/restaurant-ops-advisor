"""订单状态机 —— 迁移合法性校验。"""

from __future__ import annotations

from .enums import ORDER_STATES, ORDER_TRANSITIONS
from .validators import DomainValidationError, validate_enum


def can_transition(current: str, target: str) -> bool:
    return target in ORDER_TRANSITIONS.get(current, frozenset())


def transition(current: str, target: str) -> str:
    """校验并返回目标状态；非法迁移抛 DomainValidationError。"""
    validate_enum(current, ORDER_STATES, "current_state")
    validate_enum(target, ORDER_STATES, "target_state")
    if not can_transition(current, target):
        raise DomainValidationError(
            "state_machine", f"非法状态迁移 {current} -> {target}", target
        )
    return target
