"""模块结果结构 —— 规则输出与叙述分层存放。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ModuleResult:
    module: str
    status: str  # ok / skipped / rejected
    rule_output: dict = field(default_factory=dict)
    evidence: str = "D"
    narration: str = ""
    warnings: list[str] = field(default_factory=list)
