"""
渲染层 - 基类
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from ..models import Document


class BaseRenderer(ABC):
    """所有 Renderer 需实现的统一接口"""

    @abstractmethod
    def render(self, document: Document, output_path: str | Path) -> Path:
        """
        将 Document 渲染为目标格式并写入文件。
        
        返回:
            输出文件的绝对路径
        """
        ...
