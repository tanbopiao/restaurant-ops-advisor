"""营销内容规则 —— 纯函数产出活动要件，不生成对外承诺文案。

口径：受众、目标与依据全部来自规则层结论（客群分层 / 菜单频次 / 忌口覆盖），
本层只做要件组装；对外投放文案属后续人工与叙述层职责。
"""

from __future__ import annotations

from dataclasses import dataclass, field

# 低频菜品判定：期内点单量低于该值视为待激活
LOW_FREQ_THRESHOLD = 2


@dataclass(frozen=True)
class CampaignBrief:
    audience: str
    goal: str
    basis: list[str]
    channel_hint: str = ""
    constraints: list[str] = field(default_factory=list)


def campaign_briefs(
    segments: dict[str, int],
    low_freq_dishes: list[str],
    dietary_tags: dict[str, int],
) -> list[CampaignBrief]:
    """按客群分层与菜单结构产出活动要件；空输入返回空表。"""
    briefs: list[CampaignBrief] = []

    if segments.get("新客", 0) > 0:
        briefs.append(CampaignBrief(
            audience="新客",
            goal="首访转化：引导二次到访",
            basis=[f"新客 {segments['新客']} 名（无复购记录）"],
            channel_hint="到店即领",
            constraints=["不承诺折扣幅度，权益以门店实际配置为准"],
        ))
    if segments.get("普通", 0) > 0:
        briefs.append(CampaignBrief(
            audience="普通客",
            goal="频次提升：把偶发客变常客",
            basis=[f"普通客 {segments['普通']} 名（频次偏低）"],
            channel_hint="回访触达",
            constraints=["频次目标不写入对外承诺"],
        ))
    if segments.get("常客", 0) > 0 or segments.get("高价值", 0) > 0:
        vip = segments.get("高价值", 0)
        regular = segments.get("常客", 0)
        briefs.append(CampaignBrief(
            audience="常客与高价值客",
            goal="留存回馈：稳住复购基本盘",
            basis=[f"常客 {regular} 名、高价值 {vip} 名"],
            channel_hint="会员通道",
            constraints=["回馈内容以门店实际配置为准"],
        ))

    if low_freq_dishes:
        briefs.append(CampaignBrief(
            audience="全量到店客",
            goal="低频菜品激活：搭配推荐与试吃",
            basis=[f"低频菜品 {len(low_freq_dishes)} 道：{'、'.join(low_freq_dishes[:5])}"],
            channel_hint="点餐推荐位",
            constraints=["推荐不改变规则口径的点单统计"],
        ))

    top_tag = max(dietary_tags, key=dietary_tags.get) if dietary_tags else ""
    if top_tag:
        briefs.append(CampaignBrief(
            audience=f"「{top_tag}」偏好客群",
            goal="偏好覆盖：菜单标签显性化",
            basis=[f"「{top_tag}」菜品 {dietary_tags[top_tag]} 道"],
            channel_hint="菜单标注",
            constraints=["标签以菜单实际配置为准"],
        ))
    return briefs


def low_freq_dishes(ordered_qty: dict[str, int],
                    threshold: int = LOW_FREQ_THRESHOLD) -> list[str]:
    """期内点单量低于阈值的在售菜品名。"""
    return sorted(name for name, qty in ordered_qty.items() if qty < threshold)
