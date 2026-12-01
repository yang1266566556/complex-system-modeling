"""小熊猫寻路：对照课件《强化学习入门》复现用的格子世界。

阅读顺序建议：
1. coords.py     界面坐标（从 1 起）和代码坐标（从 0 起）怎么换算
2. env.py        地图规则、状态转移、奖励、终止、step()
3. episode.py    把一串动作跑成 (s, a, r, s') 交互记录
4. reproduce.py  课件三次演示和课堂练习，带标准答案核对
5. learn.py      课件第 20–22 页的 ε-greedy 与 Q 学习（课堂界面本身没有学习）
6. plots.py      复现报告用图
7. gui.py        可点击的课堂界面，并增加坐标对照、候选格子和课件预设路线
"""

from .coords import ACTIONS, ACTION_NAMES, ACTION_ORDER, fmt_code, fmt_ui, to_code, to_ui
from .env import COURSE, MapConfig, GridWorldEnv, StepRecord
from .episode import run_actions, run_policy

__all__ = [
    "ACTIONS",
    "ACTION_NAMES",
    "ACTION_ORDER",
    "fmt_code",
    "fmt_ui",
    "to_code",
    "to_ui",
    "COURSE",
    "MapConfig",
    "GridWorldEnv",
    "StepRecord",
    "run_actions",
    "run_policy",
]
