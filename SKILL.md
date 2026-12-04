---
name: restaurant-ops-advisor
description: 面向中小餐饮门店的规则型经营诊断：菜单工程、经营日报、差评预警，规则内核可复算。
---

# 餐饮经营参谋（Restaurant Ops Advisor）

当用户要给中小餐饮门店做经营诊断（菜单工程分析、日报、差评预警）时使用。规则型内核，结论可复算，离线可跑演示。

## 用法

```bash
python3 -m unittest discover -s tests -v   # 78 项单测
python3 demo_offline.py   # 离线演示
```

## 输出说明

经营诊断报告（菜单工程建议、日报指标、差评预警）；全部结论可回溯到规则。
