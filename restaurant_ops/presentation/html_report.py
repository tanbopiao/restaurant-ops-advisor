"""自包含 HTML 演示面板渲染 —— 只做展示，不回写规则结论。"""

from __future__ import annotations

import html
import json

from ..agents.result import ModuleResult
from ..agents.pipeline import PipelineResult

MODULE_LABEL = {
    "menu_diagnostics": "菜单工程",
    "order_advice": "点餐话术",
    "daily_report": "经营日报",
    "review_alert": "差评预警",
    "retention": "复购分层（二期）",
    "margin_board": "毛利看板（二期）",
    "marketing_content": "营销内容（二期）",
    "site_competition": "选址竞争（三期）",
}

GRADE_COLOR = {"A": "#34d399", "B": "#60a5fa", "C": "#fbbf24", "D": "#94a3b8"}
STATUS_COLOR = {"ok": "#34d399", "skipped": "#94a3b8", "rejected": "#f87171"}


def _esc(v) -> str:
    return html.escape(str(v))


def _module_card(m: ModuleResult) -> str:
    label = MODULE_LABEL.get(m.module, m.module)
    grade_color = GRADE_COLOR.get(m.evidence, "#94a3b8")
    status_color = STATUS_COLOR.get(m.status, "#94a3b8")
    body = json.dumps(m.rule_output, ensure_ascii=False, indent=2)
    warnings = "".join(f"<li>{_esc(w)}</li>" for w in m.warnings)
    alerts = ""
    if m.module == "review_alert" and m.rule_output.get("alerts"):
        rows = "".join(
            f"<tr><td>{_esc(a['review_id'])}</td><td>{_esc(a['store_id'])}</td>"
            f"<td><span class='tag'>{_esc(a['level'])}</span></td>"
            f"<td>{_esc(a['content'])}</td></tr>"
            for a in m.rule_output["alerts"]
        )
        alerts = (
            "<table class='alerts'><thead><tr><th>单号</th><th>门店</th><th>级别</th><th>摘要</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>"
        )
    return f"""
    <div class="card">
      <div class="card-head">
        <h3>{_esc(label)}</h3>
        <span class="status" style="color:{status_color}">{_esc(m.status)}</span>
        <span class="grade" style="color:{grade_color}">证据 {_esc(m.evidence)}</span>
      </div>
      {alerts}
      <pre>{_esc(body)}</pre>
      {f'<ul class="warn">{warnings}</ul>' if warnings else ''}
    </div>"""


def render_html(result: PipelineResult, meta: dict) -> str:
    s = result.summary
    cards = "".join(_module_card(m) for m in result.modules)
    flags = f"{s.get('guard_hit', 0)}"
    errs = f"{s.get('adapter_error', 0)}"
    narr_status = "已接入模型叙述" if any(m.narration for m in result.modules) else "未接入模型（规则结论独立完整）"
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>餐谋 · 餐饮经营诊断 Agent</title>
<style>
  :root {{ --bg:#0b1020; --panel:#131a2e; --line:#24304d; --text:#e2e8f0; --muted:#94a3b8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--text); font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:28px 20px 60px; }}
  .banner {{ background:linear-gradient(90deg,#7c2d12,#b45309); color:#fff; padding:10px 16px; border-radius:10px; font-weight:600; }}
  header h1 {{ font-size:24px; margin:18px 0 6px; }}
  .meta {{ color:var(--muted); font-size:13px; line-height:1.7; }}
  .stats {{ display:grid; grid-template-columns:repeat(5,1fr); gap:12px; margin:20px 0; }}
  .stat {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:14px; }}
  .stat .n {{ font-size:22px; font-weight:700; }}
  .stat .l {{ color:var(--muted); font-size:12px; margin-top:4px; }}
  .grid {{ display:grid; grid-template-columns:repeat(2,1fr); gap:16px; }}
  .card {{ background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:16px; }}
  .card-head {{ display:flex; align-items:center; gap:10px; margin-bottom:10px; }}
  .card-head h3 {{ margin:0; font-size:16px; }}
  .tag {{ background:var(--line); border-radius:6px; padding:2px 8px; font-size:12px; }}
  pre {{ background:#0d1424; border:1px solid var(--line); border-radius:10px; padding:12px; font-size:12px; overflow:auto; color:#cbd5e1; }}
  table.alerts {{ width:100%; border-collapse:collapse; margin:8px 0; font-size:13px; }}
  table.alerts th,table.alerts td {{ border-bottom:1px solid var(--line); padding:8px; text-align:left; }}
  ul.warn {{ margin:8px 0 0; color:#fbbf24; font-size:12px; }}
  footer {{ margin-top:30px; color:var(--muted); font-size:12px; line-height:1.8; }}
  @media (max-width:820px) {{ .grid{{grid-template-columns:1fr;}} .stats{{grid-template-columns:repeat(2,1fr);}} }}
</style>
</head>
<body>
<div class="wrap">
  <div class="banner">⚠ 合成演示数据（SYNTHETIC）— 仅用于样机演示，不用于真实经营决策</div>
  <header>
    <h1>餐谋 · 餐饮经营诊断 Agent</h1>
    <div class="meta">
      门店：{_esc(meta.get('store_id','DEMO-STORE'))} ｜ 数据性质：{_esc('合成' if meta.get('synthetic') else '未知')} ｜ 模型叙述：{_esc(narr_status)}
    </div>
  </header>
  <section class="stats">
    <div class="stat"><div class="n">{_esc(s.get('module_total',0))}</div><div class="l">模块总数</div></div>
    <div class="stat"><div class="n">{_esc(s.get('ok',0))}</div><div class="l">已跑通</div></div>
    <div class="stat"><div class="n">{_esc(s.get('skipped',0))}</div><div class="l">占位待后续</div></div>
    <div class="stat"><div class="n">{flags}</div><div class="l">守卫命中</div></div>
    <div class="stat"><div class="n">{errs}</div><div class="l">适配错误</div></div>
  </section>
  <section class="grid">
    {cards}
  </section>
  <footer>
    {_esc(meta.get('note',''))}<br>
    本面板结论由规则内核产出；接入真实经营数据须先取得数据源授权，模型叙述通道按配置可选启用。
  </footer>
</div>
</body>
</html>"""
