"""
内容组装层 - 把分析结果填入模板，输出 Document
（纯标准库实现，使用 string.Template 替代 Jinja2，手动解析 YAML 子集）
"""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from string import Template

from ..models import AnalysisBundle, BlockType, Document

TEMPLATES_DIR = Path(__file__).parent / "templates"


def _flatten_dict(d: dict, prefix: str = "") -> dict[str, str]:
    """将嵌套 dict 展平为 'a.b.c' 形式的 key-value，值转为字符串"""
    items: dict[str, str] = {}
    for k, v in d.items():
        key = f"{prefix}{k}" if prefix else k
        if isinstance(v, dict):
            items.update(_flatten_dict(v, prefix=f"{key}_"))
        else:
            items[key] = str(v)
    return items


def compose(template_name: str, bundle: AnalysisBundle) -> Document:
    """
    读取模板文件，用分析结果填充，返回 Document。
    
    模板格式：简单的行格式
        TITLE: ...
        ## type: text
    """
    template_path = TEMPLATES_DIR / f"{template_name}.txt"
    if not template_path.exists():
        raise FileNotFoundError(f"模板不存在: {template_path}")

    raw = template_path.read_text(encoding="utf-8")

    # 构建替换变量
    data = asdict(bundle)
    # 展平 trend 字段
    variables: dict[str, str] = {}
    trend = data.get("trend", {})
    for k, v in trend.items():
        variables[f"trend_{k}"] = str(v)
    # 额外处理 ma_values 展示
    ma_values = trend.get("ma_values", {})
    ma_lines = []
    for window, value in ma_values.items():
        ma_lines.append(f"MA{window}: ${value}")
    variables["trend_ma_lines"] = " | ".join(ma_lines) if ma_lines else "N/A"

    # 用 string.Template 安全替换 ($变量名)
    tmpl = Template(raw)
    rendered = tmpl.safe_substitute(variables)

    # 解析渲染后的文本为 Document
    doc = Document()
    for line in rendered.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("TITLE:"):
            doc.title = line[6:].strip()
            continue
        # 格式: TYPE: content
        if ":" in line:
            type_part, _, content = line.partition(":")
            type_part = type_part.strip().lower()
            content = content.strip()
            if type_part in ("h1", "h2", "h3", "p", "bullet", "quote"):
                doc.add(type_part, content)
            else:
                # 未识别的类型当作正文
                doc.add("p", line)
        else:
            doc.add("p", line)

    return doc
