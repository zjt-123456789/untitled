"""
编排层 - Pipeline
fetch → analyze → compose → render
"""
from __future__ import annotations

from pathlib import Path

from .analyzers.trend import analyze_trend
from .composer.composer import compose
from .fetchers.csv_fetcher import CsvFetcher
from .models import AnalysisBundle
from .renderers.docx import DocxRenderer


def run(
    csv_path: str | Path,
    period_days: int = 90,
    ma_windows: list[int] | None = None,
    template: str = "oil_report",
    output_path: str | Path = "docs/oil_price_analysis.docx",
) -> Path:
    """
    执行完整 Pipeline，返回输出文件路径。
    """
    if ma_windows is None:
        ma_windows = [5, 20, 60]

    # 1. Fetch
    fetcher = CsvFetcher(csv_path)
    data = fetcher.fetch(period_days=period_days)
    print(f"[fetch] 加载 {len(data)} 条数据")

    # 2. Analyze
    trend = analyze_trend(data, ma_windows=ma_windows)
    bundle = AnalysisBundle(trend=trend)
    print(f"[analyze] 趋势: {trend.trend_direction}, 涨跌幅: {trend.change_pct}%")

    # 3. Compose
    document = compose(template, bundle)
    print(f"[compose] 生成文档 '{document.title}', {len(document.blocks)} 个内容块")

    # 4. Render
    renderer = DocxRenderer()
    result_path = renderer.render(document, output_path)
    size = result_path.stat().st_size
    print(f"[render] 输出: {result_path} ({size} bytes)")

    return result_path
