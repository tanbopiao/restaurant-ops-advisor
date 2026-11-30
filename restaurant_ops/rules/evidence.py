"""证据分级规则 —— A/B/C/D 纯规则口径，与 schema 字典 evidence_grade 对齐。

规则：LLM 仅可补充叙述字段，不得覆盖规则分数、样本量与价格证据。
"""

from __future__ import annotations

from dataclasses import dataclass, field

# 样本量阈值（可由门店配置覆盖）
SAMPLE_FULL = 30
SAMPLE_BASIC = 10
COVERAGE_FULL = 0.9


@dataclass(frozen=True)
class EvidenceVerdict:
    grade: str
    eligible_for_decision: bool
    reasons: list[str] = field(default_factory=list)


def grade_evidence(
    has_source: bool,
    sample_size: int,
    field_coverage: float,
    params_traceable: bool,
    is_synthetic: bool = False,
) -> EvidenceVerdict:
    """按可核来源/样本量/字段覆盖/参数追溯给证据等级。

    - A：来源明确、样本充分、覆盖完整、参数可追溯
    - B：来源明确、样本基本充分、少量缺失已标注
    - C：来源部分可核、样本有限，或含模拟数据（须显式标注）
    - D：弱证据/不可溯源，仅作线索，不得进入规则裁决
    """
    reasons: list[str] = []

    if not has_source:
        reasons.append("来源不可溯源")
        return EvidenceVerdict("D", False, reasons)

    if sample_size < SAMPLE_BASIC:
        reasons.append(f"样本量有限({sample_size}<{SAMPLE_BASIC})")
        return EvidenceVerdict("C", False, reasons)

    if is_synthetic:
        reasons.append("含模拟/合成数据，仅作演示口径")
        return EvidenceVerdict("C", False, reasons)

    if (
        sample_size >= SAMPLE_FULL
        and field_coverage >= COVERAGE_FULL
        and params_traceable
    ):
        reasons.append("来源明确、样本充分、覆盖完整、参数可追溯")
        return EvidenceVerdict("A", True, reasons)

    reasons.append("来源明确、样本基本充分、少量字段缺失已标注")
    return EvidenceVerdict("B", True, reasons)
