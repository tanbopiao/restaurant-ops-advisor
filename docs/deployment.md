# 部署与运行指南

## 环境要求

- Python 3.10+
- 无第三方运行时依赖；标准库即可跑通演示与全部单测。

## 本地运行（离线，默认）

```bash
cd restaurant-ops-advisor

# 运行单测
PYTHONPATH=. python3 -m unittest discover -s restaurant_ops/tests -q

# 生成演示产物（不调用外部模型）
PYTHONPATH=. python3 run_demo.py
```

产物位于 `demo_output/`：

- `demo_report.html`：自包含暗色面板，无外部脚本 / 样式引用，可直接用浏览器离线打开。
- `demo_result.json`：结构化规则结果快照（模块结论、证据等级、告警、守卫与适配错误计数）。

## 可选：接入模型叙述通道

模型通道默认关闭。需要对话式叙述时，接入 OpenAI 兼容端点：

```bash
export LLM_PROVIDER=openai_compatible      # 或 xfyun
export LLM_BASE_URL=https://<your-host>/v1  # 兼容端点根，含 /v1 前缀
export LLM_MODEL=<model-name>              # 例如 spark-x2.5-1.7b
export LLM_API_KEY=<your-key>

PYTHONPATH=. python3 run_demo.py --llm
```

说明：

- 凭证只从环境变量读取，不写入配置文件或产物；`LLM_API_KEY` 仅在进程内使用。
- 通道超时、鉴权失败、返回格式异常时自动降级为空叙述，规则链路不中断。
- 模型只转述规则快照，不修改规则结论。

## 配置文件（可选）

复制 `config.template.json` 为 `config.json`，按需调整门店阈值、通道开关与数据源；`run_demo.py --config <路径>` 加载。

```bash
cp config.template.json config.json
PYTHONPATH=. python3 run_demo.py --config config.json
```

配置约定：

- `llm.api_key_env` 填**环境变量名**，不填密钥本体；未启用时通道返回 `None`，自动降级。
- 数据源 `sources.*.auth_env` 同理，只存环境变量名。
- 外部通道与远程数据源默认 `enabled: false`。

## 接入真实数据源

适配层定义了菜单 / 订单 / 会员 / 评论四类适配器契约（见 `restaurant_ops/adapters/base.py`）。CSV 适配器已可直接解析行数据；远程适配器为契约骨架，接入真实 POS / 外卖 / 会员 / 评论平台时：

1. 先取得平台或客户的数据授权，遵守平台数据规则。
2. 实现对应适配器的拉取与字段映射，错误挂到适配器 `.errors` 供审计，不中断整体流水线。
3. 在配置中启用对应数据源并注入凭证环境变量。

## 静态演示页面

`demo_output/demo_report.html` 为自包含文件，可直接挂到任意静态站点（对象存储 / 静态托管 / 官网目录）作为离线演示；该页面只展示规则结果快照，不含实时模型调用。若需线上实时对话，须由服务端注入模型凭证并部署后端通道，不能在纯静态页面中暴露密钥。
