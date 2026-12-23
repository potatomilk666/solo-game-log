"""Y2K 复古终端视觉渲染模块（推荐第 3 个阅读的文件）。

你会在这里学到的 Python 知识点：
1. ANSI 转义码：不用任何第三方库，在终端里输出霓虹青、洋红、酸绿配色
2. unicodedata.east_asian_width：正确计算中英文混排时的显示宽度，让表格严丝合缝
3. 字符串切片与拼接：画出进度条、星级评分和复古边框
"""

from __future__ import annotations

import os
import sys
import unicodedata
from typing import Optional

from .models import Game, STATUS_LABELS


class Theme:
    """控制终端 ANSI 颜色输出。如果环境不支持颜色，则自动输出纯文本。"""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    CYAN = "\033[96m"
    PINK = "\033[95m"
    LIME = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    GRAY = "\033[90m"
    WHITE = "\033[97m"

    def __init__(self, use_color: Optional[bool] = None) -> None:
        if use_color is None:
            # 遵守社区通用的 NO_COLOR 环境变量约定，且只在真正的终端里启用彩色
            env_disabled = "NO_COLOR" in os.environ
            self.enabled = (not env_disabled) and sys.stdout.isatty()
        else:
            self.enabled = use_color

    def paint(self, text: str, *codes: str) -> str:
        """给文字包上颜色代码；禁用颜色时原样返回文字。"""
        if not self.enabled or not codes:
            return text
        return f"{''.join(codes)}{text}{self.RESET}"


def display_width(text: str) -> int:
    """计算字符串在等宽终端里实际占用的列数。

    为什么不能直接用 len(text)？
    因为一个英文字符占 1 列，但一个中文汉字通常占 2 列。
    """
    width = 0
    for ch in text:
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            width += 2
        else:
            width += 1
    return width


def truncate_text(text: str, max_width: int) -> str:
    """按显示列数截断过长的文本，超出部分自动加上省略号 …。"""
    if display_width(text) <= max_width:
        return text

    result = []
    current = 0
    for ch in text:
        ch_w = 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
        if current + ch_w > max_width - 1:
            break
        result.append(ch)
        current += ch_w
    return "".join(result) + "…"


def pad_right(text: str, target_width: int) -> str:
    """把文字右侧补齐空格到指定显示列数（兼容中英文混排）。"""
    clipped = truncate_text(text, target_width)
    padding = max(0, target_width - display_width(clipped))
    return clipped + (" " * padding)


def format_rating(rating: Optional[int]) -> str:
    """把 1~10 分格式化成直观的 5 颗星 + 数字，例如 ★★★★☆ 9/10。"""
    if rating is None:
        return "未评分"
    full_stars = rating // 2
    half_star = 1 if rating % 2 == 1 else 0
    empty_stars = 5 - full_stars - half_star
    stars = "★" * full_stars + "✦" * half_star + "☆" * empty_stars
    return f"{stars} {rating:>2}/10"


def format_progress_bar(percent: float, width: int = 20) -> str:
    """把 0~100 的百分比画成复古方块进度条，例如 [████████░░░░] 66.7%。"""
    clamped = max(0.0, min(100.0, percent))
    filled = round((clamped / 100.0) * width)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {clamped:5.1f}%"


def status_badge(status: str, theme: Theme) -> str:
    """为 4 种游戏状态返回带 Y2K 专属配色的徽章。"""
    label = f"[{STATUS_LABELS.get(status, status)}]"
    padded = pad_right(label, 8)
    color_map = {
        "playing": (theme.CYAN, theme.BOLD),
        "completed": (theme.LIME, theme.BOLD),
        "wishlist": (theme.PINK, theme.BOLD),
        "paused": (theme.YELLOW,),
    }
    return theme.paint(padded, *color_map.get(status, ()))


def render_banner(theme: Theme, total_games: int, save_path_label: str) -> str:
    """渲染顶部 Y2K 复古系统标题栏。"""
    top = "╔" + "═" * 64 + "╗"
    mid = "╠" + "═" * 64 + "╣"
    bot = "╚" + "═" * 64 + "╝"

    title_line = pad_right("  ✦ SOLO_GAME_LOG // Y2K.VER 1.0          [1P ONLY · SAVE 01]", 64)
    sub_line = pad_right(f"  单机游戏通关记录本 & 抽签器 · 当前存档：{total_games} 款游戏", 64)
    path_line = pad_right(f"  存档路径：{save_path_label}", 64)

    lines = [
        theme.paint(top, theme.CYAN),
        theme.paint("║", theme.CYAN)
        + theme.paint(title_line, theme.PINK, theme.BOLD)
        + theme.paint("║", theme.CYAN),
        theme.paint(mid, theme.CYAN),
        theme.paint("║", theme.CYAN)
        + theme.paint(sub_line, theme.WHITE)
        + theme.paint("║", theme.CYAN),
        theme.paint("║", theme.CYAN)
        + theme.paint(path_line, theme.GRAY)
        + theme.paint("║", theme.CYAN),
        theme.paint(bot, theme.CYAN),
    ]
    return "\n".join(lines)


def render_game_table(games: list[Game], theme: Theme, heading: str = "游戏存档列表") -> str:
    """把游戏列表渲染成整齐的终端表格。"""
    lines = [
        "",
        theme.paint(f"✦ {heading}（共 {len(games)} 款）", theme.CYAN, theme.BOLD),
    ]

    if not games:
        lines.append(theme.paint("  （这里空空如也，快去添加一款喜欢的单机游戏吧！）", theme.GRAY))
        return "\n".join(lines)

    divider = theme.paint("─" * 82, theme.GRAY)
    header = (
        f"  {pad_right('ID', 4)} "
        f"{pad_right('状态', 8)} "
        f"{pad_right('游戏名', 30)} "
        f"{pad_right('平台', 10)} "
        f"{pad_right('时长', 8)} "
        f"{pad_right('评分', 12)}"
    )
    lines.append(divider)
    lines.append(theme.paint(header, theme.BOLD, theme.BLUE))
    lines.append(divider)

    for game in games:
        id_col = theme.paint(pad_right(f"#{game.id}", 4), theme.GRAY)
        status_col = status_badge(game.status, theme)
        title_col = theme.paint(pad_right(game.title, 30), theme.WHITE, theme.BOLD)
        platform_col = theme.paint(pad_right(game.platform, 10), theme.CYAN)
        hours_str = f"{game.hours:.1f}h" if game.hours > 0 else "-"
        hours_col = pad_right(hours_str, 8)
        rating_str = format_rating(game.rating)
        rating_col = theme.paint(
            pad_right(rating_str, 12),
            theme.YELLOW if game.rating is not None else theme.GRAY,
        )

        lines.append(f"  {id_col} {status_col} {title_col} {platform_col} {hours_col} {rating_col}")

        # 如果有写一句话感想，就优雅地缩进显示在下一行
        if game.note:
            note_preview = truncate_text(game.note, 66)
            lines.append(theme.paint(f"         └─ 感想：{note_preview}", theme.GRAY))

    lines.append(divider)
    return "\n".join(lines)


def render_stats_panel(stats: dict[str, object], theme: Theme) -> str:
    """渲染个人玩家统计面板。"""
    status_counts = stats["status_counts"]
    assert isinstance(status_counts, dict)

    completion_rate = float(stats["completion_rate"])  # type: ignore[arg-type]
    avg_rating = stats["avg_rating"]
    top_game = stats["top_game"]

    avg_text = f"{avg_rating} / 10" if avg_rating is not None else "暂无评分"
    if isinstance(top_game, Game):
        fav_text = f"{top_game.title}（{top_game.rating}/10 · {top_game.hours:.1f}h）"
    else:
        fav_text = "暂无（先给喜欢的游戏打个分吧）"

    bar = format_progress_bar(completion_rate, width=22)

    lines = [
        "",
        theme.paint("╔" + "═" * 64 + "╗", theme.PINK),
        theme.paint("║", theme.PINK)
        + theme.paint(pad_right("  ✦ PLAYER_01 STATS // 单机玩家档案统计", 64), theme.LIME, theme.BOLD)
        + theme.paint("║", theme.PINK),
        theme.paint("╠" + "═" * 64 + "╣", theme.PINK),
        theme.paint("║", theme.PINK)
        + pad_right(
            f"  总收录：{stats['total']} 款    "
            f"在玩：{status_counts['playing']}  "
            f"已通关：{status_counts['completed']}  "
            f"想玩：{status_counts['wishlist']}  "
            f"搁置：{status_counts['paused']}",
            64,
        )
        + theme.paint("║", theme.PINK),
        theme.paint("║", theme.PINK)
        + theme.paint(pad_right(f"  通关率：{bar}", 64), theme.CYAN)
        + theme.paint("║", theme.PINK),
        theme.paint("║", theme.PINK)
        + pad_right(
            f"  累计游玩时长：{stats['total_hours']} 小时    平均评分：{avg_text}",
            64,
        )
        + theme.paint("║", theme.PINK),
        theme.paint("║", theme.PINK)
        + pad_right(f"  主力游戏平台：{stats['top_platform']}", 64)
        + theme.paint("║", theme.PINK),
        theme.paint("║", theme.PINK)
        + theme.paint(pad_right(f"  当前最高分最爱：{fav_text}", 64), theme.YELLOW)
        + theme.paint("║", theme.PINK),
        theme.paint("╚" + "═" * 64 + "╝", theme.PINK),
    ]
    return "\n".join(lines)


def render_lucky_pick(game: Optional[Game], theme: Theme) -> str:
    """渲染「今晚玩什么」随机抽签卡片。"""
    if game is None:
        return theme.paint(
            "\n✦ 当前没有处于「在玩」或「想玩」状态的游戏，快先添加几款吧！",
            theme.YELLOW,
        )

    lines = [
        "",
        theme.paint("┌" + "─" * 62 + "┐", theme.LIME),
        theme.paint("│", theme.LIME)
        + theme.paint(pad_right("  🎲 TONIGHT'S PICK // 今晚就玩这款！", 62), theme.LIME, theme.BOLD)
        + theme.paint("│", theme.LIME),
        theme.paint("├" + "─" * 62 + "┤", theme.LIME),
        theme.paint("│", theme.LIME)
        + theme.paint(pad_right(f"  ▶ {game.title}", 62), theme.WHITE, theme.BOLD)
        + theme.paint("│", theme.LIME),
        theme.paint("│", theme.LIME)
        + pad_right(
            f"    状态：{game.status_label}   平台：{game.platform}   已玩：{game.hours:.1f}h",
            62,
        )
        + theme.paint("│", theme.LIME),
    ]
    if game.note:
        lines.append(
            theme.paint("│", theme.LIME)
            + theme.paint(pad_right(f"    备注：{game.note}", 62), theme.CYAN)
            + theme.paint("│", theme.LIME)
        )
    lines.append(theme.paint("└" + "─" * 62 + "┘", theme.LIME))
    return "\n".join(lines)
