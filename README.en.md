# restaurant-ops-advisor

[中文](README.md) | English

A **rule-based business-analysis agent** for single-store and small-chain restaurants: feed structured data (menu, orders, members, reviews) into a recomputable rule kernel and get menu diagnostics, ordering talking points, daily business reports and negative-review alerts. The LLM channel is **pluggable** — it only turns rule conclusions into plain-language narration, and never participates in or overrides rule scoring.

- **Zero third-party dependencies**: pure Python standard library; demos and unit tests run without installing anything extra.
- **Rules separated from models**: conclusions live in the rule layer; the narration layer only reads rule snapshots. When the model is unavailable, narration degrades to empty output while the rule pipeline stays intact.
- **Input guard first**: free text is screened for injection / role-overreach / tool intent before entering model context, with graceful degradation.
- **No credentials on disk**: API keys are injected via environment variables only; config files store variable names, and the external channel is off by default.
- **Synthetic demo data**: ships a fictional single-store sample explicitly marked `SYNTHETIC`; no real customer data is connected.

## Working modules (phase 1 + 2, 8 total)

| Module | Description |
| --- | --- |
| Menu engineering `menu_diagnostics` | Dish list, prices, spice levels, availability and order frequency; warns on missing cost data instead of forcing margin grading. |
| Ordering advice `order_advice` | Order structures, dietary-restriction tag distribution and note highlights (rule-based; generates no external promises). |
| Daily report `daily_report` | Order / member / negative-review counts and member-tier aggregation. |
| Review alerts `review_alert` | Per-review risk grading (low / medium / high / critical), with summaries of high-risk and repeat negative reviews. |
| Retention tiers `retention` | Full member tiering (high-value / regular / ordinary / new) + per-member churn risk grading; medium-and-above risks enter the alert list. |
| Margin board `margin_board` | Dishes with cost data ranked by gross margin; dishes missing cost are counted separately, and if none have cost data the board is skipped with a warning. |
| Marketing content `marketing_content` | Campaign essentials (audience / goal / basis) by member tier, low-frequency dishes and dietary tags; generates no externally-facing promise copy. |
| Site competition `site_competition` | Weighted three-factor scoring (foot traffic / competition density / rent pressure: good / fair / cautious); skipped with a warning when no site data exists. |

## Quick start

Requirements: Python 3.10+, no third-party dependencies.

```bash
# Enter the repo root
cd restaurant-ops-advisor

# 1. Run all unit tests (78 items)
PYTHONPATH=. python3 -m unittest discover -s restaurant_ops/tests -q

# 2. Run the demo offline (no external model calls)
PYTHONPATH=. python3 run_demo.py

# 3. Open the generated demo panel
#    demo_output/demo_report.html   — self-contained HTML, opens offline in any browser
#    demo_output/demo_result.json  — structured snapshot of rule results
```

## Optional: connect an LLM for plain-language narration

The model channel is off by default. To demo conversational narration, connect any **OpenAI-compatible** free model endpoint (e.g. iFlytek Spark `spark-x2.5-1.7b`):

```bash
export LLM_PROVIDER=openai_compatible
export LLM_BASE_URL=https://<your-host>/v1      # compatible endpoint root, including the /v1 prefix
export LLM_MODEL=spark-x2.5-1.7b
export LLM_API_KEY=<your-key>                    # in-process use only, never written to disk

PYTHONPATH=. python3 run_demo.py --llm
```

The model may only elaborate on the rule snapshot; it **must not modify rule scores, sample sizes, price evidence or evidence grades**. On channel timeout, auth failure or abnormal returns, narration degrades to empty output and the rule pipeline continues uninterrupted.

## Directory layout

```
restaurant-ops-advisor/
├── run_demo.py               one-command demo entry (offline / --llm modes)
├── config.template.json      config template (channel off by default; keys store env-var names only)
├── docs/                     product notes, deployment guide, architecture
└── restaurant_ops/
    ├── config.py             store thresholds / channel / data-source config models
    ├── domain/               domain models, enum whitelists, state machines, boundary validation
    ├── rules/                rule kernel (pure functions): evidence grading / menu / margin / retention / reviews
    ├── adapters/             data-source adapters: CSV implementation + remote adapter contract
    ├── agents/               orchestration pipeline, input guard, model channel, narration layer, module results
    ├── mock/                 synthetic demo data (SYNTHETIC)
    ├── presentation/         HTML panel rendering and demo assembly
    └── tests/                domain / rules / adapter / orchestration / channel / demo unit tests
```

## Data and compliance boundaries

- The built-in `mock/` data is synthetic, for prototype demos only, and **must not drive real business decisions**.
- Before connecting real POS, delivery, membership or review data, obtain the corresponding platform's or customer's authorization and follow the platform's data rules.
- Demo and production are isolated; rule thresholds, endpoints and credential env-var names are all config-driven, never hardcoded in the rule layer.

## License

MIT — see [LICENSE](LICENSE).

## Skill packaging

The repo root ships a `SKILL.md` (Agent Skills format): name/description front matter plus usage and output notes, ready to mount into any agent that supports skills.

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">Huodou Cloud AIOS · Website</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">More works · Portal</a>
</p>

<p align="center"><sub>Portal links auto-appended · append-only · Powered by YUANSHU</sub></p>
<!-- PORTAL:END -->
