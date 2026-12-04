"""编排流水线 —— 拉数 → 守卫前置 → 模块规则出分 → 可选叙述层 → 汇总。

关闭叙述层（默认 NullNarrator）时规则链路完整；规则分不被叙述文本覆盖。
适配器可为空插槽；真实 API 适配器未授权前不产生外部调用。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..adapters.base import MenuAdapter, MemberAdapter, OrderAdapter, ReviewAdapter
from .guard import InputGuard
from .modules import Context, MODULES
from .narrator import Narrator, NullNarrator
from .result import ModuleResult


@dataclass(frozen=True)
class PipelineResult:
    modules: list[ModuleResult] = field(default_factory=list)
    summary: dict = field(default_factory=dict)
    guard_flags: list[dict] = field(default_factory=list)
    adapter_errors: list[dict] = field(default_factory=list)


class RestaurantOpsPipeline:
    def __init__(
        self,
        menu_adapter: MenuAdapter | None = None,
        order_adapter: OrderAdapter | None = None,
        member_adapter: MemberAdapter | None = None,
        review_adapter: ReviewAdapter | None = None,
        narrator: Narrator | None = None,
        guard: InputGuard | None = None,
        site_facts: dict | None = None,
    ):
        self.menu_adapter = menu_adapter
        self.order_adapter = order_adapter
        self.member_adapter = member_adapter
        self.review_adapter = review_adapter
        self.site_facts = site_facts
        self.narrator: Narrator = narrator or NullNarrator()
        self.guard = guard or InputGuard()

    def _collect_errors(self, adapter, label: str, sink: list[dict]) -> None:
        errs = getattr(adapter, "errors", [])
        for e in errs:
            sink.append({"source": label, "row": e.row_no, "message": e.message})

    def run(self) -> PipelineResult:
        adapter_errors: list[dict] = []

        menu = self.menu_adapter.fetch_menu() if self.menu_adapter else []
        orders = self.order_adapter.fetch_orders() if self.order_adapter else []
        members = self.member_adapter.fetch_members() if self.member_adapter else []
        reviews = self.review_adapter.fetch_reviews() if self.review_adapter else []

        for adapter, label in (
            (self.menu_adapter, "menu"), (self.order_adapter, "order"),
            (self.member_adapter, "member"), (self.review_adapter, "review"),
        ):
            if adapter is not None:
                self._collect_errors(adapter, label, adapter_errors)

        guard_flags: list[dict] = []
        # 自由文本过守卫；命中降级，不进入规则样本与叙述层
        for r in reviews:
            g = self.guard.sanitize(r.content)
            if not g.allowed:
                guard_flags.append({"ref": r.review_id, "field": "content", "flags": g.flags})
        for o in orders:
            g = self.guard.sanitize(o.order_note)
            if not g.allowed:
                guard_flags.append({"ref": o.order_id, "field": "order_note", "flags": g.flags})

        ctx = Context(menu=menu, orders=orders, members=members, reviews=reviews, site_facts=self.site_facts)
        results = [module(ctx, self.narrator) for module in MODULES]

        summary = {
            "module_total": len(results),
            "ok": sum(1 for r in results if r.status == "ok"),
            "skipped": sum(1 for r in results if r.status == "skipped"),
            "evidence_grades": sorted({r.evidence for r in results}),
            "guard_hit": len(guard_flags),
            "adapter_error": len(adapter_errors),
        }
        return PipelineResult(
            modules=results,
            summary=summary,
            guard_flags=guard_flags,
            adapter_errors=adapter_errors,
        )
