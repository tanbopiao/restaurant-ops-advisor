"""字段与枚举校验器 —— 越界即抛 DomainValidationError，不猜测填充。"""

from __future__ import annotations


class DomainValidationError(ValueError):
    """领域对象校验失败；携带字段名与违规值。"""

    def __init__(self, field: str, message: str, value=None):
        self.field = field
        self.value = value
        super().__init__(f"[{field}] {message}")


def validate_enum(value: str, allowed: frozenset[str], field: str) -> str:
    if value not in allowed:
        raise DomainValidationError(
            field, f"非法枚举值，允许集合={sorted(allowed)}", value
        )
    return value


def validate_nonempty_str(value: str, field: str, max_len: int | None = None) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DomainValidationError(field, "非空字符串必填", value)
    if max_len is not None and len(value) > max_len:
        raise DomainValidationError(field, f"长度超过上限 {max_len}", value)
    return value.strip()


def validate_int_min(value: int, minimum: int, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise DomainValidationError(field, "须为整数", value)
    if value < minimum:
        raise DomainValidationError(field, f"不得小于 {minimum}", value)
    return value


def validate_nonneg_decimal(value: float, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DomainValidationError(field, "须为数值", value)
    if value < 0:
        raise DomainValidationError(field, "不得为负", value)
    return float(value)


def validate_tags(tags: list[str], allowed: frozenset[str], field: str) -> list[str]:
    if not isinstance(tags, list):
        raise DomainValidationError(field, "须为标签列表", tags)
    seen: list[str] = []
    for tag in tags:
        if tag not in allowed:
            raise DomainValidationError(field, f"非法标签 {tag}，允许={sorted(allowed)}", tag)
        if tag not in seen:
            seen.append(tag)
    return seen
