#!/usr/bin/env python3
"""程序入口文件（推荐最后阅读，把前面 4 个模块串起来）。

常用运行方式：
  python3 main.py           # 进入交互式 Y2K 主菜单
  python3 main.py --demo    # 零操作直接预览完整效果（使用示例数据）
  python3 main.py --pick    # 快速抽一款「今晚玩什么」
  python3 main.py --stats   # 直接查看单机玩家统计面板
  python3 main.py --export  # 一键导出 Markdown 游戏清单

你会在这里学到的 Python 知识点：
1. argparse：让脚本支持 --demo、--pick 等专业命令行参数
2. if __name__ == "__main__": Python 标准的程序入口写法
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

from solo_game_log import __version__
from solo_game_log.app import run_interactive
from solo_game_log.storage import (
    DEFAULT_DATA_PATH,
    DEFAULT_EXPORT_PATH,
    SAMPLE_DATA_PATH,
    compute_stats,
    export_markdown,
    load_games,
    pick_random_game,
)
from solo_game_log.ui import (
    Theme,
    render_banner,
    render_game_table,
    render_lucky_pick,
    render_stats_panel,
)


def build_parser() -> argparse.ArgumentParser:
    """定义命令行支持的所有参数与中文帮助说明。"""
    parser = argparse.ArgumentParser(
        prog="solo-game-log",
        description="✦ Y2K 复古终端风单机游戏通关记录本 & 今晚玩啥抽签器",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"solo-game-log {__version__}",
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=DEFAULT_DATA_PATH,
        help="指定 JSON 存档文件路径（默认：data/games.json）",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_EXPORT_PATH,
        help="指定 Markdown 导出路径（默认：exports/my_games.md）",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="关闭终端 ANSI 彩色输出",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="演示模式：直接用示例存档展示列表、统计和随机抽签",
    )
    parser.add_argument(
        "--pick",
        action="store_true",
        help="快捷抽签：直接抽一款「今晚玩什么」并退出",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="快捷统计：直接打印个人玩家数据面板并退出",
    )
    parser.add_argument(
        "--export",
        action="store_true",
        help="快捷导出：把当前游戏存档导出为 Markdown 文件",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """解析命令行参数，决定进入快捷模式还是完整交互菜单。"""
    parser = build_parser()
    args = parser.parse_args(argv)
    use_color = False if args.no_color else None
    theme = Theme(use_color=use_color)

    if args.demo:
        games = load_games(data_path=SAMPLE_DATA_PATH, seed_from_sample=False)
        print(render_banner(theme, len(games), "data/sample_games.json (演示模式)"))
        print(render_game_table(games, theme, heading="单机游戏示例存档"))
        print(render_stats_panel(compute_stats(games), theme))
        print(render_lucky_pick(pick_random_game(games), theme))
        return 0

    if args.pick or args.stats or args.export:
        games = load_games(data_path=args.data)
        if args.stats:
            print(render_stats_panel(compute_stats(games), theme))
        if args.pick:
            print(render_lucky_pick(pick_random_game(games), theme))
        if args.export:
            saved = export_markdown(games, args.output)
            print(theme.paint(f"✔ 已导出 Markdown 清单到：{saved}", theme.LIME))
        return 0

    run_interactive(
        data_path=args.data,
        export_path=args.output,
        use_color=use_color,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
