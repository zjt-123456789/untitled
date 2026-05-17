"""
分析引擎 - 趋势分析（纯标准库，不依赖 pandas/numpy）
"""
from __future__ import annotations

import math

from ..models import TrendResult


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _std(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    m = _mean(values)
    variance = sum((x - m) ** 2 for x in values) / (len(values) - 1)
    return math.sqrt(variance)


def analyze_trend(data: list[dict], ma_windows: list[int] | None = None) -> TrendResult:
    """
    对价格数据进行趋势分析。
    
    参数:
        data: list[dict]，至少包含 close 键
        ma_windows: 移动均线窗口列表，默认 [5, 20, 60]
    
    返回:
        TrendResult 数据类
    """
    if ma_windows is None:
        ma_windows = [5, 20, 60]

    if not data:
        return TrendResult()

    closes = [row["close"] for row in data]
    period_days = len(closes)

    start_price = closes[0]
    end_price = closes[-1]
    change_pct = round((end_price - start_price) / start_price * 100, 2)

    max_price = max(closes)
    min_price = min(closes)

    # 日收益率波动率
    returns = []
    for i in range(1, len(closes)):
        if closes[i - 1] != 0:
            returns.append((closes[i] - closes[i - 1]) / closes[i - 1])
    volatility = round(_std(returns) * 100, 2) if returns else 0.0

    # 移动均线（取最新值）
    ma_values: dict[int, float] = {}
    for w in ma_windows:
        if len(closes) >= w:
            ma_values[w] = round(_mean(closes[-w:]), 2)

    # 简单趋势判断
    if change_pct > 5:
        trend_direction = "上行"
    elif change_pct < -5:
        trend_direction = "下行"
    else:
        trend_direction = "震荡"

    return TrendResult(
        period_days=period_days,
        start_price=start_price,
        end_price=end_price,
        change_pct=change_pct,
        max_price=max_price,
        min_price=min_price,
        volatility=volatility,
        ma_values=ma_values,
        trend_direction=trend_direction,
    )
