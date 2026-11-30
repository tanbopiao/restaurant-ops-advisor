#!/usr/bin/env python3
"""最小样例：离线跑通规则内核，打印四个模块的规则结论。

零外部调用、零第三方依赖，直接运行：

    PYTHONPATH=. python3 examples/minimal_rules_run.py

模型叙述通道在此样例中保持关闭（NullNarrator），只演示规则层输出；
完整演示（含 HTML 面板与可选模型叙述）见仓库根目录 run_demo.py。
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from restaurant_ops.agents.narrator import NullNarrator  # noqa: E402
from restaurant_ops.presentation.demo_pipeline import build_demo_pipeline  # noqa: E402


def main() -> int:
    result = build_demo_pipeline(narrator=NullNarrator()).run()

    print(f"守卫命中: {result.guard_flags or '无'}｜适配错误: {result.adapter_errors or '无'}")
    for m in result.modules:
        status = {"ok": "跑通", "skipped": "占位"}.get(m.status, m.status)
        print(f"\n[{m.module}] {status}")
        if m.warnings:
            print("  告警:", "; ".join(m.warnings))
        if m.rule_output:
            for key, value in list(m.rule_output.items())[:4]:
                print(f"  {key}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
