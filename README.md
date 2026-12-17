# 餐饮经营参谋 · Restaurant Ops Advisor

[中文](README.md) | English

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
面向单店与小型连锁餐饮的**规则型经营分析 Agent**：把菜单、订单、会员、评论等结构化数据喂给可复算的规则内核，输出菜单诊断、点餐要点、经营日报与差评预警；大模型通道**可插拔**，只负责把规则结论转成通俗叙述，不参与、也不覆盖规则打分。

- **零第三方依赖**：纯 Python 标准库实现，无需安装额外包即可跑通演示与单测。
- **规则与模型分离**：结论由规则层持有，叙述层只读规则快照；模型不可用时自动降级为空叙述，规则链路仍完整。
- **输入前置守卫**：自由文本进入模型上下文前先做注入 / 越权角色 / 工具意图拦截降级。
- **凭证不落盘**：API Key 只通过环境变量注入，配置文件只存变量名；外部通道默认关闭。
- **合成演示数据**：内置单店虚构样例并显式标注 `SYNTHETIC`，不接入任何真实客户数据。

## 已跑通模块（一期 + 二期，共 8 个）

| 模块 | 说明 |
| --- | --- |
| 菜单工程 `menu_diagnostics` | 菜品清单、售价、辣度、在售状态与点单频次；缺成本价时给出缺数告警，不强行算毛利分级。 |
| 点餐话术 `order_advice` | 订单结构、忌口标签分布与备注要点汇总（规则口径，不生成对外承诺）。 |
| 经营日报 `daily_report` | 订单 / 会员 / 差评计数与会员分层聚合。 |
| 差评预警 `review_alert` | 逐条评论风险分级（low / medium / high / critical），汇总高风险与重复差评。 |
| 复购分层 `retention` | 全会员分层统计（高价值 / 常客 / 普通 / 新客）+ 逐人流失风险评级，中高风险进预警名单。 |
| 毛利看板 `margin_board` | 有成本数据的菜品按毛利率排序；缺成本菜品单独计数，全无成本则跳过并告警。 |
| 营销内容 `marketing_content` | 按客群分层、低频菜品与忌口标签产出活动要件（受众 / 目标 / 依据），不生成对外承诺文案。 |
| 选址竞争 `site_competition` | 人流 / 竞争密度 / 租金压力三因子加权评分（优 / 中 / 谨慎）；无选址数据时跳过并告警。 |

## 快速开始

环境要求：Python 3.10+，无需安装第三方依赖。

```bash
# 进入仓库根目录
cd restaurant-ops-advisor

# 1. 运行全部单测（78 项）
PYTHONPATH=. python3 -m unittest discover -s restaurant_ops/tests -q

# 2. 离线跑演示（不调用任何外部模型）
PYTHONPATH=. python3 run_demo.py

# 3. 打开生成的演示面板
#    demo_output/demo_report.html   —— 自包含 HTML，可离线浏览器打开
#    demo_output/demo_result.json  —— 结构化规则结果快照
```


## Agent 一键接入

给智能体/Agent 用的最短路径：

```bash
# 1. 安装
git clone https://github.com/tanbopiao/restaurant-ops-advisor.git && cd restaurant-ops-advisor

# 3. 验证（从源码克隆本仓后）
# 见 README 快速开始
```

完整自装手册（环境确认 → 安装 → 接入方式 → 验证 → 常见问题）见 **[docs/agent-setup.md](docs/agent-setup.md)**；何时用哪个组件见根目录 `SKILL.md`。
## 可选：接入大模型做通俗叙述

默认关闭模型通道。需要演示对话式叙述时，可接入任意 **OpenAI 兼容**的免费模型端点（如讯飞星火 `spark-x2.5-1.7b`）：

```bash
export LLM_PROVIDER=openai_compatible
export LLM_BASE_URL=https://<your-host>/v1      # 兼容端点根，含 /v1 前缀
export LLM_MODEL=spark-x2.5-1.7b
export LLM_API_KEY=<your-key>                    # 仅进程内使用，不写入文件

PYTHONPATH=. python3 run_demo.py --llm
```

模型仅基于规则快照补充说明，**不得修改规则分、样本量、价格证据与证据等级**；通道超时、鉴权失败或返回异常时自动降级为空叙述，不中断规则链路。

## 目录结构

```
restaurant-ops-advisor/
├── run_demo.py               一键演示入口（离线 / --llm 两种模式）
├── config.template.json      配置模板（通道默认关闭，密钥只存环境变量名）
├── docs/                     产品说明、部署指南、架构说明
└── restaurant_ops/
    ├── config.py             门店阈值 / 通道 / 数据源配置模型
    ├── domain/               领域模型、枚举白名单、状态机、边界校验
    ├── rules/                规则内核（纯函数）：证据分级 / 菜单 / 利润 / 留存 / 差评
    ├── adapters/             数据源适配层：CSV 实现 + 远程适配器契约
    ├── agents/               编排流水线、输入守卫、模型通道、叙述层、模块结果
    ├── mock/                 合成演示数据（SYNTHETIC）
    ├── presentation/         HTML 面板渲染与演示装配
    └── tests/                领域 / 规则 / 适配 / 编排 / 通道 / 演示单测
```

## 数据与合规边界

- 内置 `mock/` 数据为合成样例，仅用于样机演示，**不用于真实经营决策**。
- 接入真实 POS、外卖、会员、评论数据前，须先取得对应平台或客户授权，并遵守平台数据规则。
- 演示与生产隔离；规则阈值、端点、凭证环境变量名均由配置层驱动，不在规则层硬编码。

## 许可证

MIT，详见 [LICENSE](LICENSE)。

## Skill 封装

仓库根目录带 `SKILL.md`（Agent Skills 格式）：name/description 前言＋用法与输出说明，可直接挂入支持技能的智能体。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is restaurant-ops-advisor?**
餐饮经营参谋 · Restaurant Ops Advisor (restaurant-ops-advisor) — 面向单店与小型连锁餐饮的规则型经营分析 Agent：把菜单、订单、会员、评论等结构化数据喂给可复算的规则内核，输出菜单诊断、点餐要点、经营日报与差评预警；大模型通道可插拔，只负责把规则结论转成通俗叙述，不参与、也不覆盖规则打分。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.
