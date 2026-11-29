"""把动作序列或策略跑成一局，得到逐步交互记录。

课件第 15 页：一次交互记作 (s_t, a_t, r_{t+1}, s_{t+1})。
第 18 页：整局回报 G_0 等于各步即时奖励相加。本课不使用折扣。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Sequence

from .env import GridWorldEnv, MapConfig, StepRecord


@dataclass
class EpisodeResult:
    records: list[StepRecord] = field(default_factory=list)
    total_reward: int = 0
    steps: int = 0
    terminated: bool = False
    reached_goal: bool = False
    hit_trap: bool = False
    truncated: bool = False  # 用完步数预算仍未结束。这不等于环境终止。

    @property
    def outcome(self) -> str:
        if self.reached_goal:
            return "goal"
        if self.hit_trap:
            return "trap"
        if self.truncated:
            return "truncated"
        return "running"


def run_actions(actions: Sequence[str], config: MapConfig | None = None) -> EpisodeResult:
    """按给定动作序列走一局。序列没走完就终止时提前停。"""
    env = GridWorldEnv(config)
    result = EpisodeResult()
    for action in actions:
        next_state, reward, terminated = env.step(action)
        assert env.last_record is not None
        result.records.append(env.last_record)
        result.total_reward = env.total_reward
        result.steps = env.steps
        result.terminated = terminated
        if next_state == env.config.goal:
            result.reached_goal = True
        if next_state in env.config.traps:
            result.hit_trap = True
        if terminated:
            break
    return result


def run_policy(
    choose: Callable[[tuple[int, int]], str],
    config: MapConfig | None = None,
    max_steps: int = 100,
) -> EpisodeResult:
    """按策略函数走一局。

    max_steps 是实验预算，不是环境规则。课堂 README 建议随机策略最多 100 步，
    用完预算时 truncated=True，环境本身并没有结束。
    """
    env = GridWorldEnv(config)
    result = EpisodeResult()
    for _ in range(max_steps):
        action = choose(env.state)
        next_state, reward, terminated = env.step(action)
        assert env.last_record is not None
        result.records.append(env.last_record)
        result.total_reward = env.total_reward
        result.steps = env.steps
        result.terminated = terminated
        if next_state == env.config.goal:
            result.reached_goal = True
        if next_state in env.config.traps:
            result.hit_trap = True
        if terminated:
            return result
    result.truncated = True
    return result
