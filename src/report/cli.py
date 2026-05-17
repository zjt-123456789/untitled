"""
入口层 - CLI
用法: python -m report [--csv CSV_PATH] [--period DAYS] [--out OUTPUT]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .pipeline import run


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(
        prog="report",
        description="数据驱动的分析报告自动生成系统",
    )
    parser.add_argument(
        "--csv", type=Path, default=Path("data/wti_daily.csv"),
        help="CSV 数据文件路径 (default: data/wti_daily.csv)",
    )
    parser.add_argument("--period", type=int, default=90, help="分析周期天数")
    parser.add_argument(
        "--out", type=Path, default=Path("docs/oil_price_analysis.docx"),
        help="输出文件路径",
    )
    parser.add_argument("--template", type=str, default="oil_report", help="报告模板名")

    args = parser.parse_args(argv)

    print("=== 报告生成系统 ===")
    print(f"数据源: {args.csv}")
    print(f"周期: {args.period} 天")
    print(f"模板: {args.template}")
    print(f"输出: {args.out}")
    print()

    try:
        result = run(
            csv_path=args.csv,
            period_days=args.period,
            ma_windows=[5, 20, 60],
            template=args.template,
            output_path=args.out,
        )
        print(f"\n✓ 报告已生成: {result}")
    except Exception as e:
        print(f"\n✗ 生成失败: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
