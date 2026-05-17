"""
数据采集层 - CSV 本地文件数据源（纯标准库，不依赖 pandas）
"""
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from .base import BaseFetcher


class CsvFetcher(BaseFetcher):
    """从本地 CSV 文件加载价格数据"""

    def __init__(self, csv_path: str | Path):
        self.csv_path = Path(csv_path)

    def fetch(self, period_days: int = 90) -> list[dict]:
        """
        读取 CSV，返回 list[dict] 格式。
        每个 dict 包含: date(datetime), open, high, low, close, volume
        """
        if not self.csv_path.exists():
            raise FileNotFoundError(f"数据文件不存在: {self.csv_path}")

        rows: list[dict] = []
        with open(self.csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append({
                    "date": datetime.strptime(row["date"].strip(), "%Y-%m-%d"),
                    "open": float(row["open"]),
                    "high": float(row["high"]),
                    "low": float(row["low"]),
                    "close": float(row["close"]),
                    "volume": int(row.get("volume", 0)),
                })

        # 按日期排序
        rows.sort(key=lambda r: r["date"])

        # 只保留最近 period_days 天
        if period_days and len(rows) > period_days:
            rows = rows[-period_days:]

        return rows
