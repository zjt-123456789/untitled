"""
通用数据模型：文档结构 & 分析结果
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


# ============================================================
# 文档块类型
# ============================================================

class BlockType(Enum):
    HEADING1 = "h1"
    HEADING2 = "h2"
    HEADING3 = "h3"
    PARAGRAPH = "p"
    BULLET = "bullet"
    QUOTE = "quote"
    IMAGE = "image"
    TABLE = "table"


@dataclass
class Block:
    """文档中的一个内容块"""
    type: BlockType
    text: str = ""
    # IMAGE 类型用 meta 存图片路径；TABLE 类型用 meta 存行列数据
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class Document:
    """结构化文档，由有序 Block 列表组成"""
    title: str = ""
    blocks: list[Block] = field(default_factory=list)

    def add(self, block_type: BlockType | str, text: str = "", **meta) -> "Document":
        """链式添加块"""
        if isinstance(block_type, str):
            block_type = BlockType(block_type)
        self.blocks.append(Block(type=block_type, text=text, meta=meta))
        return self


# ============================================================
# 分析结果
# ============================================================

@dataclass
class TrendResult:
    """趋势分析结果"""
    period_days: int = 0
    start_price: float = 0.0
    end_price: float = 0.0
    change_pct: float = 0.0          # 区间涨跌幅 (%)
    max_price: float = 0.0
    min_price: float = 0.0
    volatility: float = 0.0          # 日收益率标准差 (%)
    ma_values: dict[int, float] = field(default_factory=dict)  # {窗口: 最新均值}
    trend_direction: str = ""        # "上行" / "震荡" / "下行"


@dataclass
class AnalysisBundle:
    """一次完整分析的结果集合"""
    trend: TrendResult = field(default_factory=TrendResult)
    # 后续可扩展: correlation, regime 等
    extra: dict[str, Any] = field(default_factory=dict)
