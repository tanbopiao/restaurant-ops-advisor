#!/usr/bin/env python3
"""餐饮经营参谋 · 本地一键演示。

默认零外部调用：用内置合成数据跑规则内核，输出结构化快照与自包含 HTML 面板。
加 ``--llm`` 后可接入任意 OpenAI 兼容免费模型通道做通俗叙述；模型只转述规则快照，
不改规则结论。凭证只从环境变量读取，不写入任何文件。

环境变量（仅 ``--llm`` 时需要）：
    LLM_PROVIDER   openai_compatible / xfyun（默认 openai_compatible）
    LLM_BASE_URL   兼容端点根，含 /v1 前缀，例如 https://host/v1
    LLM_MODEL      模型名，例如 spark-x2.5-1.7b
    LLM_API_KEY    接口密钥（仅进程内使用，不落盘）
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from restaurant_ops.agents.llm_channel import build_channel  # noqa: E402
from restaurant_ops.agents.narrator import NullNarrator, SafeRemoteNarrator  # noqa: E402
from restaurant_ops.config import AppConfig, LLMChannelConfig  # noqa: E402
from restaurant_ops.mock import demo_data  # noqa: E402
from restaurant_ops.presentation.demo_pipeline import build_demo_pipeline  # noqa: E402
from restaurant_ops.presentation.html_report import render_html  # noqa: E402


def _load_config(path: str | None) -> AppConfig:
    if path and pathlib.Path(path).exists():
        raw = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        return AppConfig.from_dict(raw)
    return AppConfig.from_dict({})


def _build_narrator(use_llm: bool, cfg: AppConfig):
    if not use_llm:
        return NullNarrator()

    llm = cfg.llm
    if not llm.enabled:
        # 命令行演示：直接从环境变量读取，凭证不落地
        api_key = os.environ.get("LLM_API_KEY", "")
        if not api_key:
            print("[demo] 未提供 LLM_API_KEY，模型叙述降级为关闭。")
            return NullNarrator()
        os.environ["_RUNDEMO_LLM_KEY"] = api_key
        llm = LLMChannelConfig(
            enabled=True,
            provider=os.environ.get("LLM_PROVIDER", "openai_compatible"),
            base_url=os.environ.get("LLM_BASE_URL", ""),
            model=os.environ.get("LLM_MODEL", ""),
            api_key_env="_RUNDEMO_LLM_KEY",
        )

    channel = build_channel(llm)
    if channel is None:
        print("[demo] 通道未就绪（缺端点/模型/凭证或 provider 未注册），模型叙述降级为关闭。")
        return NullNarrator()
    return SafeRemoteNarrator(channel)


def main() -> int:
    ap = argparse.ArgumentParser(description="餐饮经营参谋本地演示")
    ap.add_argument("--config", default="", help="可选 config.json 路径")
    ap.add_argument("--llm", action="store_true", help="启用模型叙述（需环境变量提供兼容通道）")
    ap.add_argument("--out", default=str(ROOT / "demo_output"), help="产物输出目录")
    args = ap.parse_args()

    cfg = _load_config(args.config)
    narrator = _build_narrator(args.llm, cfg)
    result = build_demo_pipeline(narrator=narrator).run()

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    snapshot = {
        "summary": result.summary,
        "guard_flags": result.guard_flags,
        "adapter_errors": result.adapter_errors,
        "modules": [
            {
                "module": m.module,
                "status": m.status,
                "evidence": m.evidence,
                "rule_output": m.rule_output,
                "narration": m.narration,
                "warnings": m.warnings,
            }
            for m in result.modules
        ],
    }
    json_path = out_dir / "demo_result.json"
    html_path = out_dir / "demo_report.html"
    json_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    html_path.write_text(render_html(result, demo_data.DEMO_META), encoding="utf-8")

    s = result.summary
    print(f"[demo] 模块 {s['module_total']} ｜ 已跑通 {s['ok']} ｜ 占位 {s['skipped']} "
          f"｜ 守卫命中 {s['guard_hit']} ｜ 适配错误 {s['adapter_error']}")
    print(f"[demo] 快照：{json_path}")
    print(f"[demo] 面板：{html_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
