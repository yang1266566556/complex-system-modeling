"""环境规则。对应课件第二部分「小熊猫寻路案例」和第三部分 3.1–3.2。

和课堂 gridworld_env.py 是同一套规则，不是把文件复制过来：
- 地图、奖励、撞墙/越界留在原地，都按课件默认值写在 MapConfig 里。
- 课堂练习要改奖励、移陷阱时，创建一个新的 MapConfig 即可，
  不必去改全局常量，做完对照后也不用记得改回来。
- step() 除了返回课件里的 (新状态, 奖励, 是否结束)，
  还给出「候选格子」和这一步属于哪种情况，方便对照第 27–30 页逐步写进报告。

阅读顺序：reset -> candidate -> get_next_state -> calculate_reward -> is_terminal -> step。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import FrozenSet

from .coords import ACTIONS, ACTION_ORDER, fmt_ui, to_code


@dataclass(frozen=True)
class MapConfig:
    """一张地图的全部规则。字段都是代码坐标（从 0 开始）。"""

    rows: int = 5
    cols: int = 5
    start: tuple[int, int] = (4, 0)
    goal: tuple[int, int] = (0, 4)
    walls: FrozenSet[tuple[int, int]] = frozenset({(1, 1), (2, 1), (3, 3)})
    traps: FrozenSet[tuple[int, int]] = frozenset({(1, 2), (2, 4), (4, 3)})
    step_reward: int = -1
    goal_reward: int = 10
    trap_reward: int = -10

    def with_ui_trap_moved(self, from_ui: tuple[int, int], to_ui: tuple[int, int]) -> "MapConfig":
        """课堂练习二：把陷阱从界面坐标 A 移到界面坐标 B，其余规则不变。"""
        old, new = to_code(from_ui), to_code(to_ui)
        if old not in self.traps:
            raise ValueError(f"界面 {from_ui} 对应的 {old} 本来不是陷阱")
        traps = set(self.traps)
        traps.remove(old)
        traps.add(new)
        return MapConfig(
            rows=self.rows,
            cols=self.cols,
            start=self.start,
            goal=self.goal,
            walls=self.walls,
            traps=frozenset(traps),
            step_reward=self.step_reward,
            goal_reward=self.goal_reward,
            trap_reward=self.trap_reward,
        )

    def with_step_reward(self, step_reward: int) -> "MapConfig":
        """课堂练习一：只改普通移动/撞墙/越界的奖励。"""
        return MapConfig(
            rows=self.rows,
            cols=self.cols,
            start=self.start,
            goal=self.goal,
            walls=self.walls,
            traps=self.traps,
            step_reward=step_reward,
            goal_reward=self.goal_reward,
            trap_reward=self.trap_reward,
        )

    def in_bounds(self, state: tuple[int, int]) -> bool:
        row, col = state
        return 0 <= row < self.rows and 0 <= col < self.cols

    def cell_kind(self, state: tuple[int, int]) -> str:
        if state == self.goal:
            return "goal"
        if state in self.traps:
            return "trap"
        if state in self.walls:
            return "wall"
        if state == self.start:
            return "start"
        return "empty"

    def validate(self) -> None:
        cells = [self.start, self.goal, *self.walls, *self.traps]
        for cell in cells:
            if not self.in_bounds(cell):
                raise ValueError(f"格子 {cell} 超出地图")
        if self.start in self.walls or self.start in self.traps or self.start == self.goal:
            raise ValueError("起点不能和墙、陷阱、终点重叠")
        if self.goal in self.walls or self.goal in self.traps:
            raise ValueError("终点不能和墙、陷阱重叠")
        if self.walls & self.traps:
            raise ValueError("墙和陷阱不能重叠")


# 课件第 9、25 页的默认地图。
COURSE = MapConfig()
COURSE.validate()


@dataclass
class StepRecord:
    """一次交互 (s_t, a_t, r_{t+1}, s_{t+1})，另附对照课件需要的过程信息。"""

    step: int
    state: tuple[int, int]
    action: str
    candidate: tuple[int, int]
    next_state: tuple[int, int]
    reward: int
    terminated: bool
    blocked: bool  # 撞墙或越界，实际停在原地
    kind: str  # goal / trap / bump_wall / bump_edge / move
    total_reward: int
    rows: int = 5
    cols: int = 5

    def as_report_row(self) -> dict:
        return {
            "步": self.step,
            "原状态(界面)": fmt_ui(self.state),
            "原状态(代码)": f"{self.state[0]},{self.state[1]}",
            "动作": self.action,
            "动作名": {"up": "上", "down": "下", "left": "左", "right": "右"}[self.action],
            "候选(界面)": _fmt_candidate(self.candidate, self.rows, self.cols),
            "新状态(界面)": fmt_ui(self.next_state),
            "新状态(代码)": f"{self.next_state[0]},{self.next_state[1]}",
            "奖励": self.reward,
            "累计": self.total_reward,
            "结束": int(self.terminated),
            "情况": self.kind,
        }



def _fmt_candidate(candidate: tuple[int, int], rows: int, cols: int) -> str:
    """越界的候选格没有对应的界面格子，写成越界并给出若强行 +1 的编号。"""
    row, col = candidate
    if 0 <= row < rows and 0 <= col < cols:
        return fmt_ui(candidate)
    return f"越界({row + 1}, {col + 1})"


class GridWorldEnv:
    """环境：接收动作，按固定规则返回新状态、即时奖励、是否结束。

    state 是小熊猫所在格子。steps 和 total_reward 只是本局统计，
    不进入转移规则。地图固定时，用位置当状态就够了（课件第 11、12 页）。
    """

    def __init__(self, config: MapConfig | None = None):
        self.config = config or COURSE
        self.config.validate()
        self.reset()

    def reset(self) -> tuple[int, int]:
        """开始新回合：回到起点，步数和累计得分清零。课件第 26 页。"""
        self.state = self.config.start
        self.steps = 0
        self.total_reward = 0
        self.terminated = False
        self.last_record: StepRecord | None = None
        return self.state

    def candidate(self, state: tuple[int, int], action: str) -> tuple[int, int]:
        """只根据方向算出「想走进去的格子」，先不看墙和边界。课件第 27 页。"""
        if action not in ACTIONS:
            raise ValueError(f"未知动作：{action}；允许：{list(ACTION_ORDER)}")
        row, col = state
        dr, dc = ACTIONS[action]
        return (row + dr, col + dc)

    def get_next_state(self, state: tuple[int, int], action: str) -> tuple[int, int]:
        """状态转移：想去的格子若越界或是墙，就留在原地。课件第 28 页。

        只计算，不改环境，也不算奖励。终点和陷阱可以走进去。
        """
        nxt = self.candidate(state, action)
        if not self.config.in_bounds(nxt):
            return state
        if nxt in self.config.walls:
            return state
        return nxt

    def calculate_reward(self, next_state: tuple[int, int]) -> int:
        """奖励只看实际停留的格子。三个分支每次只命中一个。课件第 17、29 页。

        终点 +10，陷阱 -10，其余（普通移动、撞墙、越界留原位）都是普通步奖励。
        进入终点或陷阱时不再额外扣普通步的分。
        """
        cfg = self.config
        if next_state == cfg.goal:
            return cfg.goal_reward
        if next_state in cfg.traps:
            return cfg.trap_reward
        return cfg.step_reward

    def is_terminal(self, state: tuple[int, int]) -> bool:
        """走到终点或陷阱，本局结束。"""
        return state == self.config.goal or state in self.config.traps

    def classify(self, state: tuple[int, int], candidate: tuple[int, int], next_state: tuple[int, int]) -> str:
        if next_state == self.config.goal:
            return "goal"
        if next_state in self.config.traps:
            return "trap"
        if candidate != next_state:
            if not self.config.in_bounds(candidate):
                return "bump_edge"
            return "bump_wall"
        return "move"

    def step(self, action: str) -> tuple[tuple[int, int], int, bool]:
        """一次完整交互。返回 (s', r, terminated)，与课堂代码相同。

        内部顺序与课件第 30 页一致：
        先定实际位置，再算奖励，再判断是否结束，最后更新本局统计。
        撞墙或越界也计 1 步。结束后必须先 reset()，否则会报错，
        防止停在终点反复拿 +10。
        """
        if self.terminated:
            raise RuntimeError("本局已经结束，请先调用 reset() 开始新局。")
        cfg = self.config
        state = self.state
        candidate = self.candidate(state, action)
        next_state = self.get_next_state(state, action)
        reward = self.calculate_reward(next_state)
        terminated = self.is_terminal(next_state)
        self.state = next_state
        self.steps += 1
        self.total_reward += reward
        self.terminated = terminated
        self.last_record = StepRecord(
            step=self.steps,
            state=state,
            action=action,
            candidate=candidate,
            next_state=next_state,
            reward=reward,
            terminated=terminated,
            blocked=(candidate != next_state),
            kind=self.classify(state, candidate, next_state),
            total_reward=self.total_reward,
            rows=cfg.rows,
            cols=cfg.cols,
        )
        return next_state, reward, terminated
