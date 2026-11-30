"""远程数据源适配器骨架 —— 配置驱动，未就绪即抛 AdapterNotReady，不联网。

四类远程源（POS / 外卖 / 会员 / 评论）的请求构造、响应字段映射在插槽方法内，
待数据源授权 + 人工审批后补齐；本骨架不发起任何外部 HTTP 请求。
"""

from __future__ import annotations

from ..config import DataSourceConfig
from ..domain.models import Dish, MemberRecord, Order, ReviewRecord
from .base import MenuAdapter, MemberAdapter, OrderAdapter, ReviewAdapter


class AdapterNotReady(RuntimeError):
    """适配器未启用 / 缺端点 / 缺凭证，不可拉取。"""


class _RemoteBase:
    def __init__(self, config: DataSourceConfig):
        self.config = config

    def _ensure_ready(self) -> None:
        if not self.config.enabled:
            raise AdapterNotReady(f"{self.config.kind} 适配器未启用")
        if not self.config.base_url:
            raise AdapterNotReady(f"{self.config.kind} 缺 base_url")
        if self.config.credential() is None:
            raise AdapterNotReady(f"{self.config.kind} 缺凭证（环境变量未注入）")

    def _fetch_remote(self, endpoint: str):
        """HTTP 请求插槽：授权审批后在此实现限流、重试退避与错误降级。"""
        raise NotImplementedError(f"{self.config.kind} 远程拉取待授权后实现")


class RemoteMenuAdapter(_RemoteBase, MenuAdapter):
    def fetch_menu(self) -> list[Dish]:
        self._ensure_ready()
        raw = self._fetch_remote("menu")
        return [self._map_dish(r) for r in raw]

    @staticmethod
    def _map_dish(row: dict) -> Dish:
        # 字段映射插槽：对齐 domain.Dish 与源平台菜品字段
        raise NotImplementedError("菜品字段映射待源平台契约确认后实现")


class RemoteOrderAdapter(_RemoteBase, OrderAdapter):
    def fetch_orders(self) -> list[Order]:
        self._ensure_ready()
        raw = self._fetch_remote("orders")
        return [self._map_order(r) for r in raw]

    @staticmethod
    def _map_order(row: dict) -> Order:
        raise NotImplementedError("订单字段映射待源平台契约确认后实现")


class RemoteMemberAdapter(_RemoteBase, MemberAdapter):
    def fetch_members(self) -> list[MemberRecord]:
        self._ensure_ready()
        raw = self._fetch_remote("members")
        return [self._map_member(r) for r in raw]

    @staticmethod
    def _map_member(row: dict) -> MemberRecord:
        raise NotImplementedError("会员字段映射待源平台契约确认后实现")


class RemoteReviewAdapter(_RemoteBase, ReviewAdapter):
    def fetch_reviews(self) -> list[ReviewRecord]:
        self._ensure_ready()
        raw = self._fetch_remote("reviews")
        return [self._map_review(r) for r in raw]

    @staticmethod
    def _map_review(row: dict) -> ReviewRecord:
        raise NotImplementedError("评论字段映射待源平台契约确认后实现")
