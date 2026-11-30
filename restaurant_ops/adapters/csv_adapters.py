"""CSV 适配器实现 —— 绑定本地行数据，向上暴露 domain 实体契约。

解析错误不抛断整体流程，挂载到 `.errors` 供调用方审计；坏行不进入实体列表。
"""

from __future__ import annotations

from . import csv_import
from .base import MenuAdapter, MemberAdapter, OrderAdapter, ReviewAdapter
from ..domain.models import Dish, MemberRecord, Order, ReviewRecord


class CsvMenuAdapter(MenuAdapter):
    def __init__(self, rows: list[dict]):
        self._rows = rows
        self.errors: list[csv_import.ParseError] = []

    def fetch_menu(self) -> list[Dish]:
        dishes, self.errors = csv_import.parse_menu_csv(self._rows)
        return dishes


class CsvOrderAdapter(OrderAdapter):
    def __init__(self, rows: list[dict]):
        self._rows = rows
        self.errors: list[csv_import.ParseError] = []

    def fetch_orders(self) -> list[Order]:
        orders, self.errors = csv_import.parse_orders_csv(self._rows)
        return orders


class CsvMemberAdapter(MemberAdapter):
    def __init__(self, rows: list[dict]):
        self._rows = rows
        self.errors: list[csv_import.ParseError] = []

    def fetch_members(self) -> list[MemberRecord]:
        members, self.errors = csv_import.parse_members_csv(self._rows)
        return members


class CsvReviewAdapter(ReviewAdapter):
    def __init__(self, rows: list[dict]):
        self._rows = rows
        self.errors: list[csv_import.ParseError] = []

    def fetch_reviews(self) -> list[ReviewRecord]:
        reviews, self.errors = csv_import.parse_reviews_csv(self._rows)
        return reviews
