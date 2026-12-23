"""交互式主菜单与全部业务流程（推荐第 4 个阅读的文件）。

你会在这里学到的 Python 知识点：
1. while True 主循环：制作命令行交互菜单的标准写法
2. 输入校验辅助函数：用 try / except 优雅处理错误输入，防止程序崩溃
3. 函数拆分：把每个菜单选项拆成独立小函数，代码清爽易维护
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .models import COMMON_PLATFORMS, Game, STATUS_LABELS, STATUS_ORDER, today_str
from .storage import (
    DEFAULT_DATA_PATH,
    DEFAULT_EXPORT_PATH,
    compute_stats,
    export_markdown,
    filter_games,
    find_game_by_id,
    load_games,
    next_game_id,
    pick_random_game,
    save_games,
)
from .ui import (
    Theme,
    render_banner,
    render_game_table,
    render_lucky_pick,
    render_stats_panel,
)


def prompt_text(prompt: str, default: str = "", required: bool = False) -> str:
    """读取用户输入的文字，支持回车使用默认值，也支持必填校验。"""
    while True:
        suffix = f" [默认: {default}]" if default else ""
        value = input(f"{prompt}{suffix}：").strip()
        if not value:
            if default:
                return default
            if not required:
                return ""
            print("  ! 这一项不能为空，请重新输入。")
            continue
        return value


def prompt_float(prompt: str, default: float = 0.0) -> float:
    """读取非负小数（例如游玩时长 12.5 小时），输入不对会自动提示重填。"""
    while True:
        raw = input(f"{prompt} [默认: {default}]：").strip()
        if not raw:
            return default
        try:
            num = float(raw)
            if num < 0:
                print("  ! 请输入大于等于 0 的数字。")
                continue
            return round(num, 1)
        except ValueError:
            print("  ! 请输入合法的数字，例如 12 或 35.5。")


def prompt_rating(prompt: str, default: Optional[int] = None) -> Optional[int]:
    """读取 1~10 的整数评分；直接回车保持默认值，输入 0 表示清除评分。"""
    hint = f"默认: {default}" if default is not None else "回车跳过"
    while True:
        raw = input(f"{prompt} (1~10，0=清空) [{hint}]：").strip()
        if not raw:
            return default
        try:
            score = int(raw)
            if score == 0:
                return None
            if 1 <= score <= 10:
                return score
            print("  ! 评分需要在 1 到 10 之间。")
        except ValueError:
            print("  ! 请输入整数，例如 8 或 10。")


def prompt_status(default: str = "playing") -> str:
    """让用户通过数字 1~4 选择游戏状态，比手打英文更不容易出错。"""
    print("  请选择状态：")
    for idx, code in enumerate(STATUS_ORDER, start=1):
        mark = "（默认）" if code == default else ""
        print(f"    {idx}. {STATUS_LABELS[code]}{mark}")

    while True:
        raw = input("  输入编号 1~4（直接回车使用默认）：").strip()
        if not raw:
            return default
        if raw.isdigit():
            pos = int(raw)
            if 1 <= pos <= len(STATUS_ORDER):
                return STATUS_ORDER[pos - 1]
        if raw in STATUS_LABELS:
            return raw
        print("  ! 请输入 1~4 之间的数字。")


def prompt_platform(default: str = "PC") -> str:
    """提供常用单机平台编号快选，也允许直接输入任意平台名。"""
    options_text = " / ".join(f"{i}.{name}" for i, name in enumerate(COMMON_PLATFORMS, start=1))
    print(f"  常见平台：{options_text}")
    raw = input(f"  选择编号或直接输入平台名 [默认: {default}]：").strip()
    if not raw:
        return default
    if raw.isdigit():
        pos = int(raw)
        if 1 <= pos <= len(COMMON_PLATFORMS):
            return COMMON_PLATFORMS[pos - 1]
    return raw


def prompt_game_id(games: list[Game], action_name: str) -> Optional[Game]:
    """让用户输入游戏 ID 并返回对应的 Game 对象。"""
    if not games:
        print("  ! 当前还没有任何游戏记录。")
        return None

    raw = input(f"请输入要{action_name}的游戏 ID（例如 1，直接回车取消）：").strip().lstrip("#")
    if not raw:
        return None
    if not raw.isdigit():
        print("  ! 请输入数字编号。")
        return None

    target = find_game_by_id(games, int(raw))
    if target is None:
        print(f"  ! 找不到编号为 #{raw} 的游戏。")
    return target


def handle_filter_list(games: list[Game], theme: Theme) -> None:
    """菜单 2：按状态筛选或关键词搜索游戏。"""
    print("\n筛选方式：1.全部  2.在玩  3.已通关  4.想玩  5.搁置  6.关键词搜索")
    choice = input("请选择 (1~6)：").strip()

    status_map = {
        "1": (None, "全部游戏存档"),
        "2": ("playing", "正在玩的单机游戏"),
        "3": ("completed", "已通关的单机游戏"),
        "4": ("wishlist", "想玩清单"),
        "5": ("paused", "暂时搁置"),
    }

    if choice in status_map:
        status, heading = status_map[choice]
        filtered = filter_games(games, status=status)
        print(render_game_table(filtered, theme, heading=heading))
    elif choice == "6":
        kw = prompt_text("输入游戏名 / 平台 / 感想关键词", required=True)
        filtered = filter_games(games, keyword=kw)
        print(render_game_table(filtered, theme, heading=f"搜索「{kw}」的结果"))
    else:
        print("  ! 未识别的选项，已返回主菜单。")


def handle_add_game(games: list[Game], data_path: Path, theme: Theme) -> None:
    """菜单 3：添加一款新的单机游戏记录。"""
    print(theme.paint("\n✦ 添加新单机游戏（必填项只有游戏名，其他都可以直接回车）", theme.CYAN, theme.BOLD))
    title = prompt_text("游戏名称", required=True)
    platform = prompt_platform(default="PC")
    status = prompt_status(default="playing")
    hours = prompt_float("已游玩时长（小时）", default=0.0)
    rating = prompt_rating("你的评分")
    note = prompt_text("一句话感想 / 备注（可选）")

    new_game = Game(
        id=next_game_id(games),
        title=title,
        platform=platform,
        status=status,
        hours=hours,
        rating=rating,
        note=note,
    )
    games.append(new_game)
    save_games(games, data_path)
    print(theme.paint(f"\n✔ 已保存存档：#{new_game.id}《{new_game.title}》[{new_game.status_label}]", theme.LIME))


def handle_update_game(games: list[Game], data_path: Path, theme: Theme) -> None:
    """菜单 4：更新某款游戏的进度、时长、评分或一键标记通关。"""
    print(render_game_table(games, theme, heading="当前存档列表"))
    target = prompt_game_id(games, "更新")
    if target is None:
        return

    print(theme.paint(f"\n✦ 正在编辑 #{target.id}《{target.title}》（直接回车保留原值）", theme.CYAN, theme.BOLD))
    print("  快捷操作：输入 c 直接标记为「已通关」，或按回车进入逐项编辑")
    quick = input("  你的选择：").strip().lower()

    if quick == "c":
        target.status = "completed"
        target.completed_at = today_str()
        extra_hours = prompt_float("本次补充增加时长（小时，填 0 不增加）", default=0.0)
        target.hours = round(target.hours + extra_hours, 1)
        target.rating = prompt_rating("给通关后的它打个分吧", default=target.rating)
        target.note = prompt_text("写一句通关感想", default=target.note)
    else:
        target.status = prompt_status(default=target.status)
        if target.status == "completed" and not target.completed_at:
            target.completed_at = today_str()
        target.platform = prompt_platform(default=target.platform)
        target.hours = prompt_float("总游玩时长（小时）", default=target.hours)
        target.rating = prompt_rating("你的评分", default=target.rating)
        target.note = prompt_text("一句话感想", default=target.note)

    save_games(games, data_path)
    print(theme.paint(f"\n✔ 已更新存档：#{target.id}《{target.title}》", theme.LIME))


def handle_delete_game(games: list[Game], data_path: Path, theme: Theme) -> None:
    """菜单 5：删除一条游戏记录（带二次确认）。"""
    print(render_game_table(games, theme, heading="当前存档列表"))
    target = prompt_game_id(games, "删除")
    if target is None:
        return

    confirm = input(f"  确定要删除 #{target.id}《{target.title}》吗？输入 y 确认：").strip().lower()
    if confirm != "y":
        print("  已取消删除。")
        return

    games.remove(target)
    save_games(games, data_path)
    print(theme.paint(f"\n✔ 已删除：#{target.id}《{target.title}》", theme.YELLOW))


def handle_lucky_pick(games: list[Game], theme: Theme) -> None:
    """菜单 6：「今晚玩什么」随机抽签器。"""
    print("\n抽签范围：1.在玩 + 想玩（推荐）  2.仅限正在玩  3.仅限想玩清单")
    choice = input("请选择 [默认: 1]：").strip() or "1"

    scope_map = {
        "1": ("playing", "wishlist"),
        "2": ("playing",),
        "3": ("wishlist",),
    }
    statuses = scope_map.get(choice, ("playing", "wishlist"))
    picked = pick_random_game(games, statuses=statuses)
    print(render_lucky_pick(picked, theme))


def handle_export(games: list[Game], export_path: Path, theme: Theme) -> None:
    """菜单 8：导出漂亮的 Markdown 游戏清单文件。"""
    saved_path = export_markdown(games, export_path)
    print(theme.paint(f"\n✔ 已导出 Markdown 清单到：{saved_path}", theme.LIME))


def print_menu(theme: Theme) -> None:
    """打印简洁清晰的 Y2K 主菜单。"""
    menu_items = [
        ("1", "查看全部游戏"),
        ("2", "按状态筛选 / 关键词搜索"),
        ("3", "添加新单机游戏"),
        ("4", "更新进度 / 一键标记通关"),
        ("5", "删除游戏记录"),
        ("6", "🎲 今晚玩什么（随机抽签）"),
        ("7", "📊 查看个人玩家统计"),
        ("8", "📝 导出 Markdown 清单"),
        ("0", "退出存档（保存并离开）"),
    ]
    print()
    print(theme.paint("✦ MENU // 请选择操作编号：", theme.PINK, theme.BOLD))
    for key, desc in menu_items:
        key_tag = theme.paint(f"[{key}]", theme.CYAN, theme.BOLD)
        print(f"  {key_tag} {desc}")


def run_interactive(
    data_path: Path = DEFAULT_DATA_PATH,
    export_path: Path = DEFAULT_EXPORT_PATH,
    use_color: Optional[bool] = None,
) -> None:
    """启动交互式命令行主程序。"""
    theme = Theme(use_color=use_color)
    games = load_games(data_path=data_path)

    # 在顶部显示简洁的相对路径（如果不在项目目录内就显示完整路径）
    try:
        save_label = str(data_path.relative_to(Path.cwd()))
    except ValueError:
        save_label = str(data_path)

    print(render_banner(theme, len(games), save_label))

    while True:
        print_menu(theme)
        try:
            choice = input(theme.paint("\nPLAYER_01 > ", theme.LIME, theme.BOLD)).strip()
        except (KeyboardInterrupt, EOFError):
            print(theme.paint("\n\n✦ 已安全退出 SOLO_GAME_LOG，祝你游戏愉快！", theme.CYAN))
            break

        if choice == "1":
            print(render_game_table(games, theme, heading="全部单机游戏存档"))
        elif choice == "2":
            handle_filter_list(games, theme)
        elif choice == "3":
            handle_add_game(games, data_path, theme)
        elif choice == "4":
            handle_update_game(games, data_path, theme)
        elif choice == "5":
            handle_delete_game(games, data_path, theme)
        elif choice == "6":
            handle_lucky_pick(games, theme)
        elif choice == "7":
            print(render_stats_panel(compute_stats(games), theme))
        elif choice == "8":
            handle_export(games, export_path, theme)
        elif choice in ("0", "q", "quit", "exit"):
            print(theme.paint("\n✦ 存档已同步完毕，下次冒险见！PRESS START ANYTIME ✦", theme.CYAN, theme.BOLD))
            break
        else:
            print(theme.paint("  ! 请输入菜单中的数字编号 0~8。", theme.YELLOW))
