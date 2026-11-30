"""M3.5 配置层 / LLM 通道 / 远程适配器骨架单测。"""

import os
import unittest

from restaurant_ops.config import AppConfig, DataSourceConfig, LLMChannelConfig
from restaurant_ops.adapters.remote import (
    AdapterNotReady,
    RemoteMenuAdapter,
    RemoteOrderAdapter,
)
from restaurant_ops.agents.llm_channel import (
    ChannelUnavailable,
    ErnieDriver,
    build_channel,
)
from restaurant_ops.agents.narrator import NullNarrator, RemoteNarrator


class TestConfig(unittest.TestCase):
    def test_defaults_disabled(self):
        cfg = AppConfig.from_dict({})
        self.assertFalse(cfg.llm.enabled)
        self.assertEqual(cfg.sources, {})
        self.assertIsNone(cfg.source("pos"))

    def test_parse_sources(self):
        raw = {
            "llm": {"enabled": False, "provider": "none"},
            "sources": {"pos": {"enabled": False, "base_url": ""}},
        }
        cfg = AppConfig.from_dict(raw)
        self.assertIsInstance(cfg.source("pos"), DataSourceConfig)

    def test_credential_from_env(self):
        os.environ["ZR_TEST_LLM_KEY"] = "secret-x"
        try:
            cfg = LLMChannelConfig(enabled=True, api_key_env="ZR_TEST_LLM_KEY")
            self.assertEqual(cfg.credential(), "secret-x")
            off = LLMChannelConfig(enabled=False, api_key_env="ZR_TEST_LLM_KEY")
            self.assertIsNone(off.credential())
        finally:
            del os.environ["ZR_TEST_LLM_KEY"]


class TestLLMChannel(unittest.TestCase):
    def test_disabled_builds_none(self):
        self.assertIsNone(build_channel(LLMChannelConfig(enabled=False)))

    def test_unregistered_provider_none(self):
        ch = build_channel(LLMChannelConfig(enabled=True, provider="alien"))
        self.assertIsNone(ch)

    def test_ernie_not_ready_without_credential(self):
        drv = ErnieDriver(LLMChannelConfig(enabled=True, base_url="https://x", model="m"))
        with self.assertRaises(ChannelUnavailable):
            drv.chat("sys", "user")

    def test_ernie_post_slot_not_implemented(self):
        os.environ["ZR_TEST_ERNIE"] = "k"
        try:
            drv = ErnieDriver(LLMChannelConfig(
                enabled=True, base_url="https://x", model="ernie-turbo",
                api_key_env="ZR_TEST_ERNIE",
            ))
            with self.assertRaises(NotImplementedError):
                drv.chat("sys", "user")
        finally:
            del os.environ["ZR_TEST_ERNIE"]


class TestRemoteAdapters(unittest.TestCase):
    def test_disabled_adapter_not_ready(self):
        ad = RemoteOrderAdapter(DataSourceConfig(kind="pos", enabled=False))
        with self.assertRaises(AdapterNotReady):
            ad.fetch_orders()

    def test_enabled_missing_url_not_ready(self):
        ad = RemoteMenuAdapter(DataSourceConfig(kind="pos", enabled=True, auth_env="X"))
        with self.assertRaises(AdapterNotReady):
            ad.fetch_menu()

    def test_ready_fetch_slot_not_implemented(self):
        os.environ["ZR_TEST_POS"] = "k"
        try:
            ad = RemoteOrderAdapter(DataSourceConfig(
                kind="pos", enabled=True, base_url="https://x", auth_env="ZR_TEST_POS",
            ))
            with self.assertRaises(NotImplementedError):
                ad.fetch_orders()
        finally:
            del os.environ["ZR_TEST_POS"]


class TestNarratorBinding(unittest.TestCase):
    def test_remote_without_channel_slot(self):
        with self.assertRaises(NotImplementedError):
            RemoteNarrator().narrate("m", {})

    def test_remote_with_fake_channel(self):
        class FakeChannel:
            provider = "fake"
            def chat(self, system, user):
                return "叙述"
        n = RemoteNarrator(FakeChannel())
        self.assertEqual(n.narrate("m", {"a": 1}), "叙述")
        self.assertEqual(NullNarrator().narrate("m", {}), "")


if __name__ == "__main__":
    unittest.main()
