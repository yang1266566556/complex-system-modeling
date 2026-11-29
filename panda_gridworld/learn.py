"""按课件第 20–22 页写出动作选择和学习更新。

课堂界面里的动作是人来选的，程序本身不会学习。
这一模块是对照课件公式补上的「后续策略」，环境仍是同一个 GridWorldEnv。

公式对照：
- 策略  π(a|s) = P(A_t = a | S_t = s)          第 19 页
- 利用  a = arg max_a Q(s, a)                   第 20 页
- ε-greedy：以 1-ε 选当前估计最好的动作，以 ε 在四个方向里均匀随机
- 动作价值 Q^π(s,a) = E_π[G_t | S_t=s, A_t=a]   第 21 页
- 更新    Q(s,a) ← Q(s,a) + α [目标 − Q(s,a)]  第 22 页
  未结束：目标 = r + γ * max_a' Q(s', a')
  已结束：目标 = r
  本例 γ = 1。

因为地图确定、格子很少，还可以直接解贝尔曼最优方程，得到「标准答案」Q*，
用来检查 Q 学习是不是真的在学，而不是只看某一局碰巧走到了终点。
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np

from .coords import ACTION_ORDER
from .env import COURSE, GridWorldEnv, MapConfig
from .episode import run_policy


def q_update(old_q: float, reward: float, next_best: float, terminated: bool,
             alpha: float, gamma: float) -> float:
    """课件第 22 页的一次更新。next_best 在结束后不使用。"""
    target = reward if terminated else reward + gamma * next_best
    return old_q + alpha * (target - old_q)


def verify_lecture_numeric_example() -> dict:
    """课件第 22 页手算：从界面 (5, 3) 向上走到 (4, 3)。

    旧估计 2，新位置最佳估计 6，α = 0.5，γ = 1。
    目标 = −1 + 6 = 5，更新后 = 2 + 0.5 × (5 − 2) = 3.5。
    """
    old_q, reward, next_best, alpha, gamma = 2.0, -1.0, 6.0, 0.5, 1.0
    target = reward + gamma * next_best
    new_q = q_update(old_q, reward, next_best, False, alpha, gamma)
    return {
        "旧估计": old_q,
        "即时奖励": reward,
        "新位置最佳估计": next_best,
        "目标": target,
        "alpha": alpha,
        "gamma": gamma,
        "更新后": new_q,
        "课件答案": 3.5,
        "一致": abs(new_q - 3.5) < 1e-12,
    }


class QTable:
    """Q(s, a)，下标是 [行, 列, 动作序号]。未走过的格子保持 0。"""

    def __init__(self, config: MapConfig | None = None):
        self.config = config or COURSE
        self.values = np.zeros((self.config.rows, self.config.cols, len(ACTION_ORDER)))

    def q(self, state: tuple[int, int], action: str) -> float:
        return float(self.values[state[0], state[1], ACTION_ORDER.index(action)])

    def best_action(self, state: tuple[int, int], rng: np.random.Generator | None = None) -> str:
        """arg max_a Q(s, a)。并列时按 ACTION_ORDER 取第一个；也可传入 rng 随机打破并列。"""
        row = self.values[state[0], state[1]]
        if rng is None:
            return ACTION_ORDER[int(np.argmax(row))]
        best = row.max()
        choices = np.flatnonzero(np.isclose(row, best))
        return ACTION_ORDER[int(rng.choice(choices))]

    def max_q(self, state: tuple[int, int]) -> float:
        return float(self.values[state[0], state[1]].max())

    def greedy_policy(self) -> dict[tuple[int, int], str]:
        policy = {}
        cfg = self.config
        for r in range(cfg.rows):
            for c in range(cfg.cols):
                s = (r, c)
                if cfg.cell_kind(s) in {"wall", "goal", "trap"}:
                    continue
                policy[s] = self.best_action(s)
        return policy


def epsilon_greedy(table: QTable, state: tuple[int, int], epsilon: float,
                   rng: np.random.Generator) -> str:
    """第 20 页。ε = 0.1 时，90% 选当前最好，10% 四个方向均匀随机（随机时也可能抽到最好的那个）。"""
    if rng.random() < epsilon:
        return ACTION_ORDER[int(rng.integers(len(ACTION_ORDER)))]
    return table.best_action(state)


def uniform_random(rng: np.random.Generator) -> str:
    """课堂练习三：四个方向概率都是 25%。走完一局后这个概率不会变。"""
    return ACTION_ORDER[int(rng.integers(len(ACTION_ORDER)))]


@dataclass
class TrainLog:
    episode_reward: list[float] = field(default_factory=list)
    episode_steps: list[int] = field(default_factory=list)
    reached_goal: list[int] = field(default_factory=list)
    hit_trap: list[int] = field(default_factory=list)
    truncated: list[int] = field(default_factory=list)


def train_q_learning(
    episodes: int = 3000,
    alpha: float = 0.5,
    gamma: float = 1.0,
    epsilon: float = 0.1,
    max_steps: int = 100,
    seed: int = 20261129,
    config: MapConfig | None = None,
) -> tuple[QTable, TrainLog]:
    """在同一环境上用 ε-greedy 采集经验，按课件公式更新 Q。"""
    cfg = config or COURSE
    table = QTable(cfg)
    rng = np.random.default_rng(seed)
    log = TrainLog()
    env = GridWorldEnv(cfg)
    for _ in range(episodes):
        env.reset()
        while True:
            state = env.state
            action = epsilon_greedy(table, state, epsilon, rng)
            next_state, reward, terminated = env.step(action)
            a_idx = ACTION_ORDER.index(action)
            next_best = 0.0 if terminated else table.max_q(next_state)
            table.values[state[0], state[1], a_idx] = q_update(
                table.values[state[0], state[1], a_idx],
                reward,
                next_best,
                terminated,
                alpha,
                gamma,
            )
            if terminated:
                break
            if env.steps >= max_steps:
                break
        log.episode_reward.append(env.total_reward)
        log.episode_steps.append(env.steps)
        log.reached_goal.append(int(env.state == cfg.goal))
        log.hit_trap.append(int(env.state in cfg.traps))
        log.truncated.append(int((not env.terminated) and env.steps >= max_steps))
    return table, log


def value_iteration(config: MapConfig | None = None, gamma: float = 1.0,
                    tol: float = 1e-10, max_sweeps: int = 1000) -> QTable:
    """确定性环境下的最优 Q*。终端格子不再行动，Q 保持 0。

    γ = 1 时最优路径长度有限（每步至少 −1，终点可达），迭代会收敛。
    用来当「标准答案」，不把结果写进 Q 学习的表里。
    """
    cfg = config or COURSE
    env = GridWorldEnv(cfg)
    table = QTable(cfg)
    for _ in range(max_sweeps):
        delta = 0.0
        new = table.values.copy()
        for r in range(cfg.rows):
            for c in range(cfg.cols):
                s = (r, c)
                if env.is_terminal(s) or s in cfg.walls:
                    continue
                for a_idx, action in enumerate(ACTION_ORDER):
                    nxt = env.get_next_state(s, action)
                    reward = env.calculate_reward(nxt)
                    done = env.is_terminal(nxt)
                    target = reward if done else reward + gamma * table.max_q(nxt)
                    delta = max(delta, abs(target - new[r, c, a_idx]))
                    new[r, c, a_idx] = target
        table.values = new
        if delta < tol:
            return table
    raise RuntimeError(f"价值迭代 {max_sweeps} 轮仍未收敛，最大变化 {delta}")


def greedy_episode(table: QTable, config: MapConfig | None = None, max_steps: int = 100) -> "object":
    """训练结束后去掉探索，只按 arg max Q 走一局，看学会的路线。"""
    return run_policy(lambda s: table.best_action(s), config=config, max_steps=max_steps)


def moving_average(values: Sequence[float], window: int = 50) -> np.ndarray:
    x = np.asarray(values, dtype=float)
    if len(x) == 0:
        return x
    w = min(window, len(x))
    kernel = np.ones(w) / w
    return np.convolve(x, kernel, mode="valid")

