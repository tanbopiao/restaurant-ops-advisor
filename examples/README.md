# Examples

最小可运行样例。

- `minimal_rules_run.py`：离线跑通规则内核（菜单诊断 / 点餐话术 / 经营日报 / 差评预警），打印各模块规则结论。零外部调用、零第三方依赖。

```bash
PYTHONPATH=. python3 examples/minimal_rules_run.py
```

完整演示（HTML 面板、可选模型叙述）见根目录 `run_demo.py`；单测基线见 `restaurant_ops/tests/`。
