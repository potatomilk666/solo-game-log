# ✦ SOLO_GAME_LOG · 单机游戏通关记录本

[![Tests](https://github.com/potatomilk666/solo-game-log/actions/workflows/tests.yml/badge.svg)](https://github.com/potatomilk666/solo-game-log/actions/workflows/tests.yml)

> Y2K 复古终端风单机游戏通关记录本 & 「今晚玩什么」抽签器  
> **纯 Python 标准库编写 · 零外部依赖 · 配齐中文教学注释，专为编程新手边玩边学设计**

---

## ✨ 它能干什么？

- **记录单机游戏档案**：管理 `在玩 / 已通关 / 想玩 / 搁置` 四种状态，记录平台、游玩时长、1~10 分评分与一句话感想
- **按状态筛选 & 关键词搜索**：按游戏名、平台或感想快速查找记录
- **一键标记通关**：通关后直接更新总时长、补打分、自动写入通关日期
- **🎲 「今晚玩什么」随机抽签器**：从「在玩 / 想玩」清单里帮你随机抽一款，治好选择困难症
- **📊 个人玩家统计面板**：自动计算通关率进度条、累计总时长、平均分、主力平台与最高分最爱
- **📝 一键导出 Markdown 清单**：直接生成整齐的 Markdown 表格，方便贴到 GitHub 或笔记软件
- **🎨 Y2K 复古终端配色**：自带霓虹青 / 洋红 / 酸绿配色，并专门做了中英文混排等宽对齐

---

## 🖥️ 运行效果预览

```text
╔════════════════════════════════════════════════════════════════╗
║  ✦ SOLO_GAME_LOG // Y2K.VER 1.0          [1P ONLY · SAVE 01]   ║
╠════════════════════════════════════════════════════════════════╣
║  单机游戏通关记录本 & 抽签器 · 当前存档：6 款游戏              ║
║  存档路径：data/sample_games.json (演示模式)                   ║
╚════════════════════════════════════════════════════════════════╝

✦ 单机游戏示例存档（共 6 款）
──────────────────────────────────────────────────────────────────────────────────
  ID   状态     游戏名                         平台       时长     评分
──────────────────────────────────────────────────────────────────────────────────
  #1   [已通关] 塞尔达传说：旷野之息           Switch     92.5h    ★★★★★ 10/10
         └─ 感想：在海拉鲁随便瞎逛都能玩一下午，单机开放世界自由度天花板
  #2   [已通关] 空洞骑士 (Hollow Knight)       PC         46.0h    ★★★★✦  9/10
         └─ 感想：圣巢氛围与配乐太绝了，打赢螳螂领主那一下超有成就感
  #3   [在玩]   艾尔登法环 (Elden Ring)        PC         38.5h    ★★★★✦  9/10
         └─ 感想：正在探索利耶尼亚，打不过 Boss 就先到处逛街升级
  #4   [在玩]   星露谷物语 (Stardew Valley)    Steam Deck 24.0h    ★★★★✦  9/10
         └─ 感想：睡前听着雨声种田钓鱼，极度解压
──────────────────────────────────────────────────────────────────────────────────

╔════════════════════════════════════════════════════════════════╗
║  ✦ PLAYER_01 STATS // 单机玩家档案统计                         ║
╠════════════════════════════════════════════════════════════════╣
║  总收录：6 款    在玩：2  已通关：2  想玩：2  搁置：0          ║
║  通关率：[███████░░░░░░░░░░░░░░░]  33.3%                       ║
║  累计游玩时长：201.0 小时    平均评分：9.2 / 10                ║
║  主力游戏平台：PC                                              ║
║  当前最高分最爱：塞尔达传说：旷野之息（10/10 · 92.5h）         ║
╚════════════════════════════════════════════════════════════════╝
```

---

## 🚀 快速开始

只需要电脑上装有 **Python 3.9 及以上版本**，不需要 `pip install` 任何包。

### 1. 克隆仓库并进入目录

```bash
git clone https://github.com/potatomilk666/solo-game-log.git
cd solo-game-log
```

### 2. 运行程序

```bash
# 进入完整交互式菜单（首次运行会自动从 sample_games.json 生成你的个人存档 data/games.json）
python3 main.py

# 零操作先看演示效果
python3 main.py --demo

# 快捷命令：直接抽一款「今晚玩什么」
python3 main.py --pick

# 快捷命令：直接看个人统计面板
python3 main.py --stats

# 快捷命令：直接导出 Markdown 清单到 exports/my_games.md
python3 main.py --export
```

> **Windows 提示**：如果 `python3` 提示找不到，把命令里的 `python3` 换成 `python` 或 `py` 即可。

### 3. 运行单元测试

```bash
python3 -m unittest discover -s tests -v
```

---

## 📁 目录结构 & 新手阅读路线图

如果你是编程新手，**强烈推荐按下面 ① → ⑤ 的顺序读代码**，每个文件都控制在 150~250 行以内，并写好了详细的中文注释：

```text
solo-game-log/
├── main.py                      # ⑤ 程序总入口：argparse 命令行参数解析
├── solo_game_log/
│   ├── __init__.py              #    包说明与版本号
│   ├── models.py                # ① 数据结构：@dataclass 定义 Game、数据校验与字典转换
│   ├── storage.py               # ② 数据存取：JSON 读写、筛选搜索、统计、抽签与导出 Markdown
│   ├── ui.py                    # ③ 界面渲染：ANSI 配色、中英文对齐、星级评分与进度条
│   └── app.py                   # ④ 交互菜单：while True 主循环与输入防错处理
├── data/
│   └── sample_games.json        #    示例单机游戏存档（你的个人存档会保存在 data/games.json）
└── tests/
    └── test_storage.py          #    Python 自带 unittest 自动化测试示例
```

| 顺序 | 文件 | 你能学到的核心 Python 知识点 |
| :---: | :--- | :--- |
| ① | `solo_game_log/models.py` | `@dataclass`、类型标注、字典常量、`__post_init__` 校验、类方法 `@classmethod` |
| ② | `solo_game_log/storage.py` | `pathlib.Path`、`json.load/dump`、列表推导式、`Counter`、`random`、写文件 |
| ③ | `solo_game_log/ui.py` | ANSI 终端颜色、`unicodedata` 计算中文显示宽度、字符串格式化与排版 |
| ④ | `solo_game_log/app.py` | `while True` 菜单循环、`input()`、`try/except` 异常处理、函数拆分 |
| ⑤ | `main.py` | `argparse` 命令行参数、`if __name__ == "__main__"` 入口规范 |

---

## 🧪 新手魔改小挑战（学以致用！）

看懂代码后，可以试着亲手改一改，并提交属于你自己的 GitHub Commit：

1. **🟢 入门挑战**：打开 `solo_game_log/models.py`，在 `COMMON_PLATFORMS` 里加上你常用的设备（比如 `"PS4"`、`"3DS"` 或 `"ROG Ally"`）。
2. **🟢 入门挑战**：打开 `solo_game_log/ui.py`，修改 `render_banner()` 里的标题文案，换上你自己的个性口号。
3. **🟡 进阶挑战**：给 `Game` 类增加一个新字段 `genre: str = ""`（游戏类型，如 RPG / 动作 / 独立），并同步更新 `to_dict`、`from_dict` 和添加游戏时的提示。
4. **🟡 进阶挑战**：给「查看全部游戏」加上**排序功能**（比如按评分从高到低，或按游玩时长从长到短排列，提示：用 `sorted(..., key=...)`）。
5. **🔵 扩展挑战**：给 `tests/test_storage.py` 补一条属于你自己的测试用例，然后跑一遍 `python3 -m unittest discover -s tests -v` 看看是不是全绿 `OK`！

---

<div align="center">
  <sub>✦ Made with Python stdlib by <a href="https://github.com/potatomilk666">potatomilk666</a> ✦</sub>
</div>
