"""枚举白名单。

所有越界值在 validators 层拒收，不做猜测填充。
"""

# 菜品辣度
SPICE_LEVELS = frozenset({"none", "mild", "medium", "hot"})

# 忌口/饮食标签
DIETARY_TAGS = frozenset({
    "vegetarian", "vegan", "halal", "nut_free", "gluten_free",
    "spicy", "seafood", "dairy_free",
})

# 过敏原
ALLERGENS = frozenset({
    "nuts", "shellfish", "dairy", "egg", "soy", "gluten", "fish", "sesame",
})

# 菜品在售状态
DISH_STATUS = frozenset({"active", "off", "seasonal"})

# 下单渠道
CHANNELS = frozenset({"dine_in", "takeaway", "delivery", "group_buy"})

# 订单状态机节点
ORDER_STATES = frozenset({
    "created", "confirmed", "preparing", "ready",
    "completed", "cancelled", "refunded",
})

# 评价情绪
REVIEW_SENTIMENT = frozenset({"positive", "neutral", "negative"})

# 证据分级（规则口径，LLM 不得覆盖）
EVIDENCE_GRADES = frozenset({"A", "B", "C", "D"})

# 订单状态合法迁移表（单向主链路 + 允许回退/旁路）
ORDER_TRANSITIONS: dict[str, frozenset[str]] = {
    "created":    frozenset({"confirmed", "cancelled"}),
    "confirmed":  frozenset({"preparing", "cancelled"}),
    "preparing":  frozenset({"ready", "cancelled"}),
    "ready":      frozenset({"completed"}),
    "completed":  frozenset({"refunded"}),
    "cancelled": frozenset(),
    "refunded":   frozenset(),
}
