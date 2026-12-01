"""坐标与动作。

课件界面把格子写成（行，列），左上角是 (1, 1)，起点是 (5, 1)，终点是 (1, 5)。
Python 下标从 0 开始，所以代码里同一格写成 (4, 0) 和 (0, 4)。
差的就是 1。报告里引用课件时用界面坐标，读代码时用代码坐标。
"""

from __future__ import annotations

# 动作名称 -> (行变化, 列变化)。行号从上往下增大，所以「上」是行号减 1。
ACTIONS = {
    "up": (-1, 0),
    "down": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}
ACTION_NAMES = {"up": "上", "down": "下", "left": "左", "right": "右"}
# 固定顺序，Q 表、ε-greedy 随机抽动作时都按这个顺序，结果可复现。
ACTION_ORDER = ("up", "down", "left", "right")


def to_ui(state: tuple[int, int]) -> tuple[int, int]:
    """代码坐标 (行, 列) -> 课件界面坐标。例：(4, 0) -> (5, 1)。"""
    row, col = state
    return (row + 1, col + 1)


def to_code(ui_state: tuple[int, int]) -> tuple[int, int]:
    """课件界面坐标 -> 代码坐标。例：(5, 1) -> (4, 0)。"""
    row, col = ui_state
    if row < 1 or col < 1:
        raise ValueError(f"界面坐标从 1 开始，收到 {ui_state}")
    return (row - 1, col - 1)


def fmt_ui(state: tuple[int, int]) -> str:
    """写成课件那种 '(5, 1)'。"""
    row, col = to_ui(state)
    return f"({row}, {col})"


def fmt_code(state: tuple[int, int]) -> str:
    row, col = state
    return f"({row}, {col})"
