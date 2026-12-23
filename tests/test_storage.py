"""基础单元测试示例（使用 Python 自带的 unittest，无需安装 pytest）。

运行方式：
  python3 -m unittest discover -s tests -v

新手小知识：
写测试的意义在于「改完代码跑一遍测试，立刻知道有没有把原来的功能改坏」。
"""

from __future__ import annotations

import random
import tempfile
import unittest
from pathlib import Path

from solo_game_log.models import Game
from solo_game_log.storage import (
    compute_stats,
    export_markdown,
    filter_games,
    load_games,
    next_game_id,
    pick_random_game,
    save_games,
)
from solo_game_log.ui import display_width, format_progress_bar, format_rating, pad_right


class TestSoloGameLog(unittest.TestCase):
    """覆盖数据结构、读写存档、筛选、抽签、统计与排版的核心测试。"""

    def setUp(self) -> None:
        self.sample_games = [
            Game(id=1, title="塞尔达传说", platform="Switch", status="completed", hours=80.0, rating=10, note="神作"),
            Game(id=2, title="空洞骑士", platform="PC", status="playing", hours=22.5, rating=9, note="音乐好听"),
            Game(id=3, title="哈迪斯", platform="PC", status="wishlist", hours=0.0, rating=None, note="想玩"),
        ]

    def test_game_validation(self) -> None:
        """测试非法名称、非法状态和越界评分都会被拦截。"""
        with self.assertRaises(ValueError):
            Game(id=1, title="   ")
        with self.assertRaises(ValueError):
            Game(id=1, title="测试游戏", status="unknown")
        with self.assertRaises(ValueError):
            Game(id=1, title="测试游戏", rating=11)

    def test_save_and_load_roundtrip(self) -> None:
        """测试把游戏列表保存为 JSON 后，再读回来数据完全一致。"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            save_path = Path(tmp_dir) / "games.json"
            save_games(self.sample_games, save_path)
            loaded = load_games(save_path, seed_from_sample=False)

            self.assertEqual(len(loaded), 3)
            self.assertEqual(loaded[0].title, "塞尔达传说")
            self.assertEqual(loaded[1].hours, 22.5)
            self.assertIsNone(loaded[2].rating)

    def test_next_id_and_filtering(self) -> None:
        """测试自增 ID 与状态/关键词筛选。"""
        self.assertEqual(next_game_id([]), 1)
        self.assertEqual(next_game_id(self.sample_games), 4)

        playing_only = filter_games(self.sample_games, status="playing")
        self.assertEqual([g.title for g in playing_only], ["空洞骑士"])

        music_search = filter_games(self.sample_games, keyword="音乐")
        self.assertEqual([g.title for g in music_search], ["空洞骑士"])

    def test_pick_random_game(self) -> None:
        """测试「今晚玩什么」只从指定状态中抽取，且可固定随机种子复现。"""
        picked = pick_random_game(self.sample_games, statuses=("playing", "wishlist"), rng=random.Random(42))
        self.assertIsNotNone(picked)
        assert picked is not None
        self.assertIn(picked.status, ("playing", "wishlist"))

        none_picked = pick_random_game(self.sample_games, statuses=("paused",))
        self.assertIsNone(none_picked)

    def test_stats_and_markdown_export(self) -> None:
        """测试玩家统计指标与 Markdown 导出文件内容。"""
        stats = compute_stats(self.sample_games)
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["completed"], 1)
        self.assertEqual(stats["total_hours"], 102.5)
        self.assertEqual(stats["avg_rating"], 9.5)
        self.assertEqual(stats["top_platform"], "PC")
        self.assertEqual(stats["top_game"].title, "塞尔达传说")  # type: ignore[union-attr]

        with tempfile.TemporaryDirectory() as tmp_dir:
            md_path = Path(tmp_dir) / "my_games.md"
            export_markdown(self.sample_games, md_path)
            content = md_path.read_text(encoding="utf-8")
            self.assertIn("塞尔达传说", content)
            self.assertIn("102.5h", content)
            self.assertIn("## ✦ 已通关（1）", content)

    def test_ui_helpers(self) -> None:
        """测试中文显示宽度对齐、评分星级和进度条。"""
        self.assertEqual(display_width("PC"), 2)
        self.assertEqual(display_width("中文"), 4)
        self.assertEqual(display_width(pad_right("中文AB", 10)), 10)
        self.assertIn("★★★★★", format_rating(10))
        self.assertEqual(format_progress_bar(50.0, width=10), "[█████░░░░░]  50.0%")


if __name__ == "__main__":
    unittest.main()
