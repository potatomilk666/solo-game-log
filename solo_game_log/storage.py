"""本地存档读写与统计计算模块（推荐第 2 个阅读的文件）。

你会在这里学到的 Python 知识点：
1. pathlib.Path：现代 Python 处理文件路径的标准方式（跨 Windows/macOS/Linux）
2. json 模块：把列表和字典保存成人类可读的 JSON 文本文件，以及读回程序
3. 数据统计与 Markdown 文本生成：把纯数据变成统计面板和可分享的文档
"""

from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path
from typing import Optional

from .models import Game, STATUS_LABELS, STATUS_ORDER, today_str

# 项目根目录：当前文件在 solo_game_log/storage.py，往上两级就是项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "games.json"
SAMPLE_DATA_PATH = PROJECT_ROOT / "data" / "sample_games.json"
DEFAULT_EXPORT_PATH = PROJECT_ROOT / "exports" / "my_games.md"


def load_games(
    data_path: Path = DEFAULT_DATA_PATH,
    seed_from_sample: bool = True,
) -> list[Game]:
    """从 JSON 存档文件读取所有游戏记录。

    如果存档文件还不存在：
    - 当 seed_from_sample=True 且示例文件存在时，会自动复制一份示例存档，
      让新手第一次打开就能体验完整功能。
    - 否则返回空列表 []。
    """
    if not data_path.exists():
        if seed_from_sample and SAMPLE_DATA_PATH.exists():
            sample_games = _read_json_file(SAMPLE_DATA_PATH)
            save_games(sample_games, data_path)
            return sample_games
        return []

    return _read_json_file(data_path)


def _read_json_file(path: Path) -> list[Game]:
    """内部辅助函数（约定用下划线开头）：读取并解析 JSON 文件。"""
    with path.open("r", encoding="utf-8") as file:
        raw_list = json.load(file)

    if not isinstance(raw_list, list):
        raise ValueError(f"存档文件格式不正确：{path} 顶层必须是 JSON 数组")

    return [Game.from_dict(item) for item in raw_list]


def save_games(games: list[Game], data_path: Path = DEFAULT_DATA_PATH) -> None:
    """把游戏列表写入 JSON 文件。

    - parents=True, exist_ok=True：如果 data/ 文件夹不存在就自动创建
    - ensure_ascii=False：保留中文原样，不会变成 \\uXXXX 乱码
    - indent=2：漂亮地缩进，直接用记事本打开也能轻松看懂
    """
    data_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [game.to_dict() for game in games]
    with data_path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)


def next_game_id(games: list[Game]) -> int:
    """生成下一条游戏的自增编号（例如已有 1~6，就返回 7）。"""
    if not games:
        return 1
    return max(game.id for game in games) + 1


def find_game_by_id(games: list[Game], game_id: int) -> Optional[Game]:
    """按编号查找游戏，找不到返回 None。"""
    for game in games:
        if game.id == game_id:
            return game
    return None


def filter_games(
    games: list[Game],
    status: Optional[str] = None,
    keyword: str = "",
) -> list[Game]:
    """按状态和关键词筛选游戏列表（不区分英文大小写）。"""
    kw = keyword.strip().lower()
    result: list[Game] = []

    for game in games:
        if status and game.status != status:
            continue
        if kw:
            searchable = f"{game.title} {game.platform} {game.note}".lower()
            if kw not in searchable:
                continue
        result.append(game)

    return result


def pick_random_game(
    games: list[Game],
    statuses: tuple[str, ...] = ("playing", "wishlist"),
    rng: Optional[random.Random] = None,
) -> Optional[Game]:
    """从指定状态的游戏里随机抽一款「今晚玩什么」。

    传入可选的 rng 参数是为了方便单元测试时固定随机结果。
    """
    candidates = [game for game in games if game.status in statuses]
    if not candidates:
        return None
    chooser = rng or random
    return chooser.choice(candidates)


def compute_stats(games: list[Game]) -> dict[str, object]:
    """统计玩家的各项数据，用于展示 Y2K 玩家档案面板。"""
    total = len(games)
    status_counts = {status: 0 for status in STATUS_ORDER}
    for game in games:
        status_counts[game.status] = status_counts.get(game.status, 0) + 1

    completed = status_counts["completed"]
    completion_rate = round((completed / total) * 100, 1) if total > 0 else 0.0
    total_hours = round(sum(game.hours for game in games), 1)

    rated_games = [game for game in games if game.rating is not None]
    avg_rating = (
        round(sum(game.rating for game in rated_games if game.rating is not None) / len(rated_games), 1)
        if rated_games
        else None
    )

    # 统计最常玩的平台
    platform_counter = Counter(game.platform for game in games)
    top_platform = platform_counter.most_common(1)[0][0] if platform_counter else "-"

    # 找出评分最高的游戏（同分时优先游玩时长更长的）
    top_game: Optional[Game] = None
    if rated_games:
        top_game = max(rated_games, key=lambda g: (g.rating or 0, g.hours))

    return {
        "total": total,
        "status_counts": status_counts,
        "completed": completed,
        "completion_rate": completion_rate,
        "total_hours": total_hours,
        "avg_rating": avg_rating,
        "top_platform": top_platform,
        "top_game": top_game,
    }


def export_markdown(
    games: list[Game],
    output_path: Path = DEFAULT_EXPORT_PATH,
) -> Path:
    """把游戏清单导出为漂亮的 Markdown 文档，方便贴到 GitHub 或笔记软件。"""
    stats = compute_stats(games)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = [
        "# 🎮 我的单机游戏通关记录本",
        "",
        f"> 导出日期：{today_str()} · 共记录 **{stats['total']}** 款游戏 · "
        f"已通关 **{stats['completed']}** 款（{stats['completion_rate']}%）· "
        f"累计游玩 **{stats['total_hours']}h**",
        "",
    ]

    for status in STATUS_ORDER:
        group = [game for game in games if game.status == status]
        if not group:
            continue

        lines.append(f"## ✦ {STATUS_LABELS[status]}（{len(group)}）")
        lines.append("")
        lines.append("| 游戏名 | 平台 | 时长 | 评分 | 一句话感想 |")
        lines.append("| :--- | :---: | :---: | :---: | :--- |")

        for game in group:
            score_text = f"{game.rating}/10" if game.rating is not None else "-"
            hours_text = f"{game.hours:.1f}h" if game.hours > 0 else "-"
            # 防止感想里出现竖线 | 破坏 Markdown 表格结构
            safe_note = game.note.replace("|", "\\|") if game.note else "-"
            safe_title = game.title.replace("|", "\\|")
            lines.append(
                f"| {safe_title} | {game.platform} | {hours_text} | {score_text} | {safe_note} |"
            )

        lines.append("")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path
