"""配置层 —— 门店参数 / 规则阈值 / LLM 通道 / 数据源适配器配置。

铁律：密钥只记录环境变量名（api_key_env / auth_env），不落明文；
外部通道默认 enabled=False，未配置不联网。配置驱动，不硬编码进规则层。
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class LLMChannelConfig:
    enabled: bool = False
    provider: str = "none"          # none | ernie | openai_compatible | ...
    base_url: str = ""
    model: str = ""
    api_key_env: str = ""           # 环境变量名，不存密钥本体
    timeout: float = 25.0
    max_retries: int = 2

    def credential(self) -> str | None:
        """仅在启用且声明了环境变量名时读取；不命中返回 None。"""
        if not self.enabled or not self.api_key_env:
            return None
        return os.environ.get(self.api_key_env) or None


@dataclass(frozen=True)
class DataSourceConfig:
    kind: str                       # pos | delivery | membership | review
    enabled: bool = False
    base_url: str = ""
    auth_env: str = ""
    headers: dict[str, str] = field(default_factory=dict)
    rate_limit_per_min: int = 60

    def credential(self) -> str | None:
        if not self.enabled or not self.auth_env:
            return None
        return os.environ.get(self.auth_env) or None


@dataclass(frozen=True)
class StoreConfig:
    store_id: str = "DEMO-STORE"
    channel: str = "dine_in"
    thresholds: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class AppConfig:
    store: StoreConfig
    llm: LLMChannelConfig
    sources: dict[str, DataSourceConfig]

    @classmethod
    def from_dict(cls, raw: dict) -> "AppConfig":
        llm = LLMChannelConfig(**(raw.get("llm") or {}))
        sources = {
            kind: DataSourceConfig(kind=kind, **cfg)
            for kind, cfg in (raw.get("sources") or {}).items()
        }
        store = StoreConfig(**(raw.get("store") or {}))
        return cls(store=store, llm=llm, sources=sources)

    def source(self, kind: str) -> DataSourceConfig | None:
        return self.sources.get(kind)
