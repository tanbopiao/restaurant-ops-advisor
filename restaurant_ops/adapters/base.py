"""数据源适配器契约（ABC）+ 真实外部源插槽。

依赖方向：adapters 隔离数据源，向上只暴露 domain 实体；不反向依赖 rules/agents。
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..domain.models import Dish, MemberRecord, Order, ReviewRecord


class MenuAdapter(ABC):
    @abstractmethod
    def fetch_menu(self) -> list[Dish]:
        """返回菜单菜品列表。"""


class OrderAdapter(ABC):
    @abstractmethod
    def fetch_orders(self) -> list[Order]:
        """返回订单列表。"""


class MemberAdapter(ABC):
    @abstractmethod
    def fetch_members(self) -> list[MemberRecord]:
        """返回会员/复购记录列表。"""


class ReviewAdapter(ABC):
    @abstractmethod
    def fetch_reviews(self) -> list[ReviewRecord]:
        """返回评论记录列表。"""


# ---- 真实外部源占位插槽：M2 阶段不实现、不接线、不调端点 ----


class RemotePosAdapter(OrderAdapter):
    """真实 POS 系统 API 插槽。"""

    def fetch_orders(self) -> list[Order]:
        raise NotImplementedError("M2 插槽：POS API 待立项授权后实现")


class DeliveryPlatformAdapter(OrderAdapter):
    """外卖平台 API 插槽。"""

    def fetch_orders(self) -> list[Order]:
        raise NotImplementedError("M2 插槽：外卖平台 API 待授权后实现")


class MembershipSaaSAdapter(MemberAdapter):
    """会员 SaaS API 插槽。"""

    def fetch_members(self) -> list[MemberRecord]:
        raise NotImplementedError("M2 插槽：会员 SaaS API 待授权后实现")


class ReviewPlatformAdapter(ReviewAdapter):
    """点评/评论平台 API 插槽。"""

    def fetch_reviews(self) -> list[ReviewRecord]:
        raise NotImplementedError("M2 插槽：评论平台 API 待授权后实现")
