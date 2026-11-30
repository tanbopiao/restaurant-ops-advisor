"""叙述层端口 —— LLM 可插拔、可整体关闭。

契约：narrator 只读规则快照，返回叙述字符串；不得回写/覆盖规则分、样本量、价格证据。
默认 NullNarrator（关闭 LLM，零外部调用）；RemoteNarrator 绑定通道，
通道未注入时保持插槽语义，不发起外部请求。
"""

from __future__ import annotations

import json
from typing import Protocol, runtime_checkable


@runtime_checkable
class Narrator(Protocol):
    def narrate(self, module_name: str, rule_output: dict) -> str:
        """基于只读规则快照生成叙述；实现不得修改 rule_output。"""
        ...


class NullNarrator:
    """关闭叙述层：返回空串，规则链路不依赖任何模型输出。"""

    def narrate(self, module_name: str, rule_output: dict) -> str:
        return ""


class RemoteNarrator:
    """远端 LLM 叙述适配器；channel 为 None 时为未接线插槽。"""

    def __init__(self, channel=None):
        self._channel = channel

    def narrate(self, module_name: str, rule_output: dict) -> str:
        if self._channel is None:
            raise NotImplementedError("叙述通道未注入；待立项授权后实现")
        system = (
            "你是餐饮经营参谋的叙述层。只基于给定规则快照补充通俗说明，"
            "不得修改、推翻或覆盖规则分、样本量、价格证据与证据等级。"
        )
        user = f"模块：{module_name}\n规则快照：{json.dumps(rule_output, ensure_ascii=False)}"
        return self._channel.chat(system, user)


class SafeRemoteNarrator:
    """容错远端叙述适配器：通道未注入或调用失败时降级为空叙述，规则链路不中断。

    与 :class:`RemoteNarrator` 契约一致：只读规则快照，不回写规则分；
    区别在于异常被收敛为空串，便于演示与生产环境在模型不可用时继续出规则结论。
    """

    def __init__(self, channel=None):
        self._channel = channel
        self.last_error: str | None = None

    def narrate(self, module_name: str, rule_output: dict) -> str:
        self.last_error = None
        if self._channel is None:
            return ""
        try:
            return RemoteNarrator(self._channel).narrate(module_name, rule_output)
        except Exception as e:  # 通道不可用 / 超时 / 解析失败均降级
            self.last_error = str(e)
            return ""
