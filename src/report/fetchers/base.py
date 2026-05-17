"""
数据采集层 - 基类
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class BaseFetcher(ABC):
    """所有 Fetcher 需实现的统一接口"""

    @abstractmethod
    def fetch(self, period_days: int = 90) -> list[dict]:
        """
        获取数据，返回 list[dict]。
        
        约定键名：
            - date: datetime 类型
            - close: 收盘价 / 结算价
            - open, high, low: 可选
            - volume: 可选
        """
        ...
