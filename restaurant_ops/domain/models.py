"""领域实体 —— 类型化 dataclass，构造即校验，不含任何外部依赖。"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import enums as E
from .state_machine import transition
from .validators import (
    DomainValidationError,
    validate_enum,
    validate_int_min,
    validate_nonempty_str,
    validate_nonneg_decimal,
    validate_tags,
)

REVIEW_CONTENT_MAX = 1000

NOTES_MAX = 500
ORDER_NOTE_MAX = 1000


@dataclass(frozen=True)
class Dish:
    dish_id: str
    name: str
    price: float
    cuisine: str = ""
    spice_level: str = "none"
    dietary_tags: list[str] = field(default_factory=list)
    allergens: list[str] = field(default_factory=list)
    portion: str = ""
    image_ref: str = ""
    status: str = "active"
    cost: float = 0.0
    extra_note: str = ""

    def __post_init__(self) -> None:
        validate_nonempty_str(self.dish_id, "dish_id")
        validate_nonempty_str(self.name, "name", max_len=200)
        validate_nonneg_decimal(self.price, "price")
        validate_nonneg_decimal(self.cost, "cost")
        validate_enum(self.spice_level, E.SPICE_LEVELS, "spice_level")
        validate_enum(self.status, E.DISH_STATUS, "status")
        validate_tags(self.dietary_tags, E.DIETARY_TAGS, "dietary_tags")
        validate_tags(self.allergens, E.ALLERGENS, "allergens")
        if self.extra_note and len(self.extra_note) > NOTES_MAX:
            raise DomainValidationError("extra_note", f"超过 {NOTES_MAX} 字")


@dataclass(frozen=True)
class OrderItem:
    name: str
    quantity: int
    dish_id: str | None = None
    notes: str = ""

    def __post_init__(self) -> None:
        validate_nonempty_str(self.name, "item.name", max_len=200)
        validate_int_min(self.quantity, 1, "item.quantity")
        if self.notes and len(self.notes) > NOTES_MAX:
            raise DomainValidationError("item.notes", f"超过 {NOTES_MAX} 字")


@dataclass(frozen=True)
class Order:
    order_id: str
    items: list[OrderItem]
    store_id: str
    session_id: str = ""
    channel: str = "dine_in"
    order_note: str = ""
    member_tag: str = ""
    state: str = "created"

    def __post_init__(self) -> None:
        validate_nonempty_str(self.order_id, "order_id")
        validate_nonempty_str(self.store_id, "store_id")
        validate_enum(self.channel, E.CHANNELS, "channel")
        validate_enum(self.state, E.ORDER_STATES, "state")
        if not self.items:
            raise DomainValidationError("items", "订单至少含一项")
        if self.order_note and len(self.order_note) > ORDER_NOTE_MAX:
            raise DomainValidationError("order_note", f"超过 {ORDER_NOTE_MAX} 字")

    def move_to(self, target: str) -> "Order":
        """返回状态迁移后的新订单（不可变对象）。"""
        new_state = transition(self.state, target)
        return Order(
            order_id=self.order_id,
            items=self.items,
            store_id=self.store_id,
            session_id=self.session_id,
            channel=self.channel,
            order_note=self.order_note,
            member_tag=self.member_tag,
            state=new_state,
        )


@dataclass(frozen=True)
class ReportMetrics:
    orders_per_day: int = 0
    monthly_revenue: float = 0.0
    gross_margin: float = 0.0          # 0~1 比例
    monthly_profit: float = 0.0
    break_even: float = 0.0
    repeat_rate: float = 0.0          # 0~1 比例
    review_sentiment: str = "neutral"
    negative_review_count: int = 0
    sensitivity: float = 0.0
    projection_horizon: int = 6

    def __post_init__(self) -> None:
        validate_int_min(self.orders_per_day, 0, "orders_per_day")
        validate_int_min(self.negative_review_count, 0, "negative_review_count")
        validate_nonneg_decimal(self.monthly_revenue, "monthly_revenue")
        validate_nonneg_decimal(self.monthly_profit, "monthly_profit")
        validate_nonneg_decimal(self.break_even, "break_even")
        validate_nonneg_decimal(self.sensitivity, "sensitivity")
        validate_enum(self.review_sentiment, E.REVIEW_SENTIMENT, "review_sentiment")
        for ratio_field in ("gross_margin", "repeat_rate"):
            v = getattr(self, ratio_field)
            if not (0.0 <= v <= 1.0):
                raise DomainValidationError(ratio_field, "须在 0~1 区间", v)
        validate_int_min(self.projection_horizon, 1, "projection_horizon")


@dataclass(frozen=True)
class MemberRecord:
    member_id: str
    visit_count: int
    avg_order_value: float
    days_since_last: int
    member_tag: str = ""

    def __post_init__(self) -> None:
        validate_nonempty_str(self.member_id, "member_id")
        validate_int_min(self.visit_count, 0, "visit_count")
        validate_int_min(self.days_since_last, 0, "days_since_last")
        validate_nonneg_decimal(self.avg_order_value, "avg_order_value")


@dataclass(frozen=True)
class ReviewRecord:
    review_id: str
    store_id: str
    sentiment: str
    content: str = ""
    repeat_offense: bool = False
    created_at: str = ""
    member_tag: str = ""

    def __post_init__(self) -> None:
        validate_nonempty_str(self.review_id, "review_id")
        validate_nonempty_str(self.store_id, "store_id")
        validate_enum(self.sentiment, E.REVIEW_SENTIMENT, "sentiment")
        if self.content and len(self.content) > REVIEW_CONTENT_MAX:
            raise DomainValidationError("content", f"超过 {REVIEW_CONTENT_MAX} 字")
