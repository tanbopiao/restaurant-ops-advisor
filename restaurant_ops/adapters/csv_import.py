"""CSV 本地导入 —— 解析为领域对象，坏行收集不中断、不猜测填充。

仅处理本地 CSV（dict 行列表）；不读取文件路径以外的外部数据源。
表头支持中英文别名；标签字段以分号 `;` 分隔。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..domain.models import Dish, MemberRecord, Order, OrderItem, ReviewRecord
from ..domain.validators import DomainValidationError

# 表头别名映射：规范字段 -> 可识别表头（小写去空格匹配）
_ALIASES: dict[str, list[str]] = {
    "dish_id": ["dish_id", "id", "菜品id", "菜品编号"],
    "name": ["name", "dish_name", "菜名", "菜品名称"],
    "price": ["price", "价格", "标价"],
    "cost": ["cost", "成本", "成本价"],
    "cuisine": ["cuisine", "菜系", "品类"],
    "spice_level": ["spice_level", "辣度"],
    "dietary_tags": ["dietary_tags", "忌口", "饮食标签"],
    "allergens": ["allergens", "过敏原"],
    "portion": ["portion", "份量"],
    "status": ["status", "状态"],
    "extra_note": ["extra_note", "备注", "制作备注"],
    "member_id": ["member_id", "会员id", "会员编号"],
    "order_id": ["order_id", "订单id", "订单编号"],
    "store_id": ["store_id", "门店id", "门店编号"],
    "session_id": ["session_id", "会话id", "渠道会话"],
    "channel": ["channel", "渠道"],
    "member_tag": ["member_tag", "会员标签"],
    "order_note": ["order_note", "整单备注"],
    "item_name": ["item_name", "name", "菜名", "单品名称"],
    "quantity": ["quantity", "数量"],
    "item_notes": ["item_notes", "notes", "单品备注"],
    "visit_count": ["visit_count", "到访次数", "消费次数"],
    "avg_order_value": ["avg_order_value", "客单价"],
    "days_since_last": ["days_since_last", "距今天数", "最近到访间隔"],
    "review_id": ["review_id", "评价id", "评价编号"],
    "sentiment": ["sentiment", "情绪", "评价倾向"],
    "content": ["content", "评价内容", "内容"],
    "repeat_offense": ["repeat_offense", "是否复发", "复发"],
    "created_at": ["created_at", "时间", "评价时间"],
}


@dataclass(frozen=True)
class ParseError:
    row_no: int
    field: str
    message: str
    raw: dict = field(default_factory=dict)


def _norm(key: str) -> str:
    return (key or "").strip().lower().replace(" ", "")


def _get(row: dict, field: str) -> str | None:
    aliases = [_norm(a) for a in _ALIASES.get(field, [field])]
    for k, v in row.items():
        if _norm(k) in aliases:
            return v
    return None


def _split_tags(value: str | None) -> list[str]:
    if not value:
        return []
    return [t.strip() for t in str(value).replace("，", ";").split(";") if t.strip()]


def _to_int(value, field: str) -> int:
    return int(str(value).strip())


def _to_float(value, field: str) -> float:
    return float(str(value).strip())


def _to_bool(value) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "是", "复发"}


def parse_menu_csv(rows: list[dict]) -> tuple[list[Dish], list[ParseError]]:
    dishes: list[Dish] = []
    errors: list[ParseError] = []
    for i, row in enumerate(rows, start=2):  # 表头占第 1 行
        try:
            dishes.append(
                Dish(
                    dish_id=str(_get(row, "dish_id") or ""),
                    name=str(_get(row, "name") or ""),
                    price=_to_float(_get(row, "price"), "price"),
                    cost=_to_float(_get(row, "cost") or 0, "cost"),
                    cuisine=str(_get(row, "cuisine") or ""),
                    spice_level=str(_get(row, "spice_level") or "none"),
                    dietary_tags=_split_tags(_get(row, "dietary_tags")),
                    allergens=_split_tags(_get(row, "allergens")),
                    portion=str(_get(row, "portion") or ""),
                    status=str(_get(row, "status") or "active"),
                    extra_note=str(_get(row, "extra_note") or ""),
                )
            )
        except (DomainValidationError, ValueError, TypeError) as e:
            errors.append(ParseError(i, getattr(e, "field", "row"), str(e), row))
    return dishes, errors


def parse_orders_csv(rows: list[dict]) -> tuple[list[Order], list[ParseError]]:
    """按 order_id 聚合单品行；同一订单多行合并为 items 列表。"""
    grouped: dict[str, list[dict]] = {}
    order_meta: dict[str, dict] = {}
    errors: list[ParseError] = []

    for i, row in enumerate(rows, start=2):
        oid = str(_get(row, "order_id") or "").strip()
        if not oid:
            errors.append(ParseError(i, "order_id", "订单编号缺失", row))
            continue
        grouped.setdefault(oid, []).append(row)
        order_meta.setdefault(oid, row)

    orders: list[Order] = []
    for oid, item_rows in grouped.items():
        meta = order_meta[oid]
        items: list[OrderItem] = []
        try:
            for r in item_rows:
                items.append(
                    OrderItem(
                        dish_id=_get(r, "dish_id"),
                        name=str(_get(r, "item_name") or ""),
                        quantity=_to_int(_get(r, "quantity"), "quantity"),
                        notes=str(_get(r, "item_notes") or ""),
                    )
                )
            orders.append(
                Order(
                    order_id=oid,
                    store_id=str(_get(meta, "store_id") or ""),
                    session_id=str(_get(meta, "session_id") or ""),
                    channel=str(_get(meta, "channel") or "dine_in"),
                    member_tag=str(_get(meta, "member_tag") or ""),
                    order_note=str(_get(meta, "order_note") or ""),
                    items=items,
                )
            )
        except (DomainValidationError, ValueError, TypeError) as e:
            errors.append(ParseError(i, getattr(e, "field", "row"), str(e), meta))
    return orders, errors


def parse_members_csv(rows: list[dict]) -> tuple[list[MemberRecord], list[ParseError]]:
    members: list[MemberRecord] = []
    errors: list[ParseError] = []
    for i, row in enumerate(rows, start=2):
        try:
            members.append(
                MemberRecord(
                    member_id=str(_get(row, "member_id") or ""),
                    visit_count=_to_int(_get(row, "visit_count"), "visit_count"),
                    avg_order_value=_to_float(_get(row, "avg_order_value"), "avg_order_value"),
                    days_since_last=_to_int(_get(row, "days_since_last"), "days_since_last"),
                    member_tag=str(_get(row, "member_tag") or ""),
                )
            )
        except (DomainValidationError, ValueError, TypeError) as e:
            errors.append(ParseError(i, getattr(e, "field", "row"), str(e), row))
    return members, errors


def parse_reviews_csv(rows: list[dict]) -> tuple[list[ReviewRecord], list[ParseError]]:
    reviews: list[ReviewRecord] = []
    errors: list[ParseError] = []
    for i, row in enumerate(rows, start=2):
        try:
            reviews.append(
                ReviewRecord(
                    review_id=str(_get(row, "review_id") or ""),
                    store_id=str(_get(row, "store_id") or ""),
                    sentiment=str(_get(row, "sentiment") or "neutral"),
                    content=str(_get(row, "content") or ""),
                    repeat_offense=_to_bool(_get(row, "repeat_offense")),
                    created_at=str(_get(row, "created_at") or ""),
                    member_tag=str(_get(row, "member_tag") or ""),
                )
            )
        except (DomainValidationError, ValueError, TypeError) as e:
            errors.append(ParseError(i, getattr(e, "field", "row"), str(e), row))
    return reviews, errors
