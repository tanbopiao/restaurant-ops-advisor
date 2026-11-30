"""LLM 通道架构 —— 端口协议、注册表与可插拔 driver。

通道默认关闭；未配置凭证/端点时自动降级，不发起任何外部请求。
决策结论始终由规则内核持有，模型通道只负责把规则快照转成通俗叙述，
不得回写或覆盖规则分、样本量、价格证据与证据等级。

支持的 provider：
- ``openai_compatible`` / ``xfyun``：OpenAI 兼容 Chat Completions 端点（标准库 urllib 实现）。
- ``ernie``：保留为插槽实现，未实连；需要时按对应 SDK 接入。
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Protocol, runtime_checkable

from ..config import LLMChannelConfig


class ChannelUnavailable(RuntimeError):
    """通道未启用 / 缺凭证 / 缺端点 / 请求失败，叙述层应降级为空。"""


@runtime_checkable
class LLMChannel(Protocol):
    provider: str

    def chat(self, system: str, user: str) -> str:
        """同步对话；实现须把规则快照视为只读，不回写规则分。"""
        ...


class _BaseDriver:
    """driver 公共就绪校验。"""

    provider = "base"

    def __init__(self, config: LLMChannelConfig):
        self.config = config

    def _ensure_ready(self) -> None:
        if not self.config.enabled:
            raise ChannelUnavailable("LLM 通道未启用")
        if not self.config.base_url:
            raise ChannelUnavailable("缺 base_url")
        if not self.config.model:
            raise ChannelUnavailable("缺 model")
        if self.config.credential() is None:
            raise ChannelUnavailable("缺 API 凭证（环境变量未注入）")

    def _messages(self, system: str, user: str) -> list[dict]:
        return [{"role": "system", "content": system}, {"role": "user", "content": user}]


class OpenCompatDriver(_BaseDriver):
    """OpenAI 兼容 Chat Completions 驱动（标准库，零第三方依赖）。

    ``base_url`` 为兼容端点根（含版本前缀，例如 ``https://host/v1``），
    驱动在其后拼接 ``/chat/completions``。凭证只从环境变量读取，不落盘。
    """

    provider = "openai_compatible"

    def _post(self, messages: list[dict]) -> str:
        key = self.config.credential()
        url = self.config.base_url.rstrip("/") + "/chat/completions"
        payload = json.dumps(
            {"model": self.config.model, "messages": messages, "temperature": 0.3}
        ).encode("utf-8")
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }
        last_error: Exception | None = None
        for attempt in range(self.config.max_retries + 1):
            try:
                req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=self.config.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, KeyError, json.JSONDecodeError) as e:
                last_error = e
                if attempt < self.config.max_retries:
                    time.sleep(0.5 * (attempt + 1))
        raise ChannelUnavailable(f"模型通道请求失败: {last_error}")

    def chat(self, system: str, user: str) -> str:
        self._ensure_ready()
        return self._post(self._messages(system, user))


class ErnieDriver(_BaseDriver):
    """AI Studio ERNIE 通道（插槽实现，未实连）。

    保留以兼容既有配置；真实接入按 AI Studio SDK 或其兼容端点补齐，
    不在本骨架内自动联网。
    """

    provider = "ernie"

    def _post(self, messages: list[dict]) -> str:
        raise NotImplementedError("ERNIE 实连待接入；骨架不自动联网")

    def chat(self, system: str, user: str) -> str:
        self._ensure_ready()
        return self._post(self._messages(system, user))


# 通道注册表：provider -> driver 构造函数
_REGISTRY: dict[str, type] = {
    "ernie": ErnieDriver,
    "openai_compatible": OpenCompatDriver,
    "xfyun": OpenCompatDriver,
}


def build_channel(config: LLMChannelConfig) -> LLMChannel | None:
    """按配置构造通道；未启用或 provider 未注册返回 None（调用方降级 Null）。"""
    if not config.enabled:
        return None
    driver_cls = _REGISTRY.get(config.provider)
    if driver_cls is None:
        return None
    return driver_cls(config)
