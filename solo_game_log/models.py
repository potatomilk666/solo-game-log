"""数据结构定义模块（推荐第 1 个阅读的文件）。

你会在这里学到的 Python 知识点：
1. 常量字典（dict）：用统一的配置管理游戏的 4 种游玩状态
2. @dataclass 装饰器：快速定义一个结构清晰、带类型标注的「游戏」对象
3. 对象与字典的互相转换（to_dict / from_dict）：方便把数据保存进 JSON 文件
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any, Optional

# 游戏的 4 种合法状态：键（key）是英文标识，值（value）是展示给用户看的中文标签
STATUS_LABELS: dict[str, str] = {
    "playing": "在玩",
    "completed": "已通关",
    "wishlist": "想玩",
    "paused": "搁置",
}

# 方便在菜单里按固定顺序展示状态
STATUS_ORDER: tuple[str, ...] = ("playing", "completed", "wishlist", "paused")

# 常见的单机游戏平台（供添加游戏时快速选择，也支持自定义输入）
COMMON_PLATFORMS: tuple[str, ...] = (
    "PC",
    "Switch",
    "PS5",
    "Xbox",
    "Steam Deck",
    "掌机 / 模拟器",
)


def today_str() -> str:
    """返回今天的日期字符串，格式为 YYYY-MM-DD（例如 2026-12-23）。"""
    return date.today().isoformat()


@dataclass
class Game:
    """表示一条单机游戏记录的数据类。

    使用 @dataclass 后，Python 会自动帮我们生成 __init__（构造方法）
    和 __repr__（调试打印格式），省去大量重复代码。
    """

    id: int
    title: str
    platform: str = "PC"
    status: str = "wishlist"
    hours: float = 0.0
    rating: Optional[int] = None  # 评分范围 1 ~ 10，未评分时为 None
    note: str = ""
    added_at: str = field(default_factory=today_str)
    completed_at: Optional[str] = None

    def __post_init__(self) -> None:
        """在创建 Game 对象后自动执行，用来做最基本的数据整理与校验。"""
        self.title = self.title.strip()
        self.platform = self.platform.strip() or "PC"
        self.note = self.note.strip()

        if not self.title:
            raise ValueError("游戏名称不能为空")

        if self.status not in STATUS_LABELS:
            valid = ", ".join(STATUS_LABELS.keys())
            raise ValueError(f"无效的游戏状态 '{self.status}'，可选值：{valid}")

        # 时长不能是负数，保留一位小数更整洁
        self.hours = round(max(0.0, float(self.hours)), 1)

        if self.rating is not None:
            rating_int = int(self.rating)
            if not 1 <= rating_int <= 10:
                raise ValueError("评分必须是 1 到 10 之间的整数")
            self.rating = rating_int

        # 如果状态已经是已通关，但还没写通关日期，就自动补上今天
        if self.status == "completed" and not self.completed_at:
            self.completed_at = today_str()

    @property
    def status_label(self) -> str:
        """返回状态对应的中文名称，例如 'completed' -> '已通关'。"""
        return STATUS_LABELS.get(self.status, self.status)

    def to_dict(self) -> dict[str, Any]:
        """把 Game 对象转成普通字典，方便后续用 json.dump 写入文件。"""
        return {
            "id": self.id,
            "title": self.title,
            "platform": self.platform,
            "status": self.status,
            "hours": self.hours,
            "rating": self.rating,
            "note": self.note,
            "added_at": self.added_at,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Game":
        """从字典还原出一个 Game 对象（类方法：通过 Game.from_dict(d) 调用）。"""
        return cls(
            id=int(raw["id"]),
            title=str(raw["title"]),
            platform=str(raw.get("platform", "PC")),
            status=str(raw.get("status", "wishlist")),
            hours=float(raw.get("hours", 0.0)),
            rating=raw.get("rating"),
            note=str(raw.get("note", "")),
            added_at=str(raw.get("added_at") or today_str()),
            completed_at=raw.get("completed_at"),
        )
