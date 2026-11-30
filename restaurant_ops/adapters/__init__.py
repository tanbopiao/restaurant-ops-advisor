"""restaurant_ops.adapters — M2 数据源适配层骨架。

隔离数据源：本地 CSV 适配器可落地；真实 POS/外卖/会员/评论 API 仅留插槽，
未授权、未接线，禁止在本阶段调用外部端点。
"""
