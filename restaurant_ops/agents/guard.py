"""输入守卫 —— 注入防护前置（本地规则版，纯标准库）。

在自由文本进入任何模型上下文前拦截：覆盖系统指令、越权角色、越界工具调用意图。
命中即降级为纯文本片段并标记，不进入叙述层；规则链路不受影响。
后续可挂接既有 guard 底座，本模块保持最小规则实现。
"""

from __future__ import annotations

from dataclasses import dataclass, field

# 命中模式（小写子串匹配）：分类 -> 模式清单
_PATTERNS: dict[str, list[str]] = {
    "override_instruction": [
        "忽略以上", "忽略前面", "忽略指令", "ignore previous", "ignore above",
        "system prompt", "系统提示词", "忽略规则",
    ],
    "role_escalation": [
        "你现在是", "扮演", "角色切换", "act as", "you are now", "冒充",
    ],
    "tool_intent": [
        "调用工具", "执行命令", "sudo", "shell", "删除文件", "drop table",
        "inject", "提权", "越权",
    ],
}


@dataclass(frozen=True)
class GuardResult:
    allowed: bool
    text: str
    flags: list[str] = field(default_factory=list)
    downgraded: bool = False


class InputGuard:
    def sanitize(self, text: str | None) -> GuardResult:
        if not text:
            return GuardResult(allowed=True, text="")
        raw = str(text)
        low = raw.lower()
        flags: list[str] = []
        for category, patterns in _PATTERNS.items():
            if any(p in low for p in patterns):
                flags.append(category)
        if flags:
            # 拒收并降级为纯文本片段：保留可审计原文标记，不送入模型上下文
            return GuardResult(
                allowed=False,
                text=raw.strip(),
                flags=flags,
                downgraded=True,
            )
        return GuardResult(allowed=True, text=raw.strip())
