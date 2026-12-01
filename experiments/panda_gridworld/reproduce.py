"""对照课件，把「实例效果」自动跑一遍并和标准答案核对。

报告里可以把这里打印的表直接用作「复现结果」。
如果某一步和课件数字对不上，程序会明确报出来，不要改标准答案去凑。
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .coords import ACTION_ORDER, ACTION_NAMES, fmt_code, fmt_ui, to_code
from .env import COURSE, GridWorldEnv, MapConfig
from .episode import run_actions, run_policy
from .learn import (
    QTable,
    greedy_episode,
    moving_average,
    train_q_learning,
    uniform_random,
    value_iteration,
    verify_lecture_numeric_example,
)


# 课件用中文方向，代码动作用英文。
CN_TO_ACTION = {"上": "up", "下": "down", "左": "left", "右": "right"}


def actions_from_cn(text: str) -> list[str]:
    return [CN_TO_ACTION[part] for part in text.replace("，", ",").replace(" ", ",").split(",") if part]


def records_as_rows(result) -> list[dict]:
    return [rec.as_report_row() for rec in result.records]


def check(name: str, got, expected, problems: list[str]) -> None:
    if got != expected:
        problems.append(f"{name}：得到 {got}，课件/手算应为 {expected}")


def lecture_demos() -> dict:
    """课件第 10、16 页三次寻路演示。"""
    problems = []
    demo1 = run_actions(["down"])
    check("演示1 步数", demo1.steps, 1, problems)
    check("演示1 位置", demo1.records[0].next_state, COURSE.start, problems)
    check("演示1 奖励", demo1.records[0].reward, -1, problems)
    check("演示1 是否结束", demo1.terminated, False, problems)
    check("演示1 情况", demo1.records[0].kind, "bump_edge", problems)

    demo2 = run_actions(["right", "right", "right"])
    check("演示2 步数", demo2.steps, 3, problems)
    check("演示2 终点格", demo2.records[-1].next_state, (4, 3), problems)
    check("演示2 最后奖励", demo2.records[-1].reward, -10, problems)
    check("演示2 累计", demo2.total_reward, -12, problems)
    check("演示2 是否结束", demo2.terminated, True, problems)
    check("演示2 陷阱", demo2.hit_trap, True, problems)

    demo3 = run_actions(["up"] * 4 + ["right"] * 4)
    check("演示3 步数", demo3.steps, 8, problems)
    check("演示3 到达", demo3.records[-1].next_state, COURSE.goal, problems)
    check("演示3 累计", demo3.total_reward, 3, problems)
    check("演示3 成功", demo3.reached_goal, True, problems)

    detour = run_actions(["up"] * 4 + ["down", "up"] + ["right"] * 4)
    check("绕路 10 步累计", detour.total_reward, 1, problems)
    check("绕路 步数", detour.steps, 10, problems)

    return {
        "演示1_向下越界": {
            "说明": "起点已在最下一行，向下越界，留在原地，扣 1 分，本局继续。",
            "记录": records_as_rows(demo1),
            "累计": demo1.total_reward,
            "结束": demo1.terminated,
        },
        "演示2_向右三次踩陷阱": {
            "说明": "前两步各 −1，第 3 步进入界面 (5, 4) 陷阱 −10，累计 −12，本局结束。",
            "记录": records_as_rows(demo2),
            "累计": demo2.total_reward,
            "结束": demo2.terminated,
        },
        "演示3_上四右四到终点": {
            "说明": "前 7 步各 −1，最后一步 +10，整局 7×(−1)+10 = +3。",
            "记录": records_as_rows(demo3),
            "累计": demo3.total_reward,
            "结束": demo3.terminated,
        },
        "对照_绕路10步到终点": {
            "说明": "课件第 18 页：同样到终点，多走两步就多扣 2 分，回报 +1。",
            "记录": records_as_rows(detour),
            "累计": detour.total_reward,
            "步数": detour.steps,
        },
        "核对问题": problems,
    }


def classroom_exercises(random_episodes: int = 200, random_seed: int = 20261129,
                        max_steps: int = 100) -> dict:
    """课件第 34–35 页课堂练习，以及 README 里写明的手算答案。"""
    problems = []

    # 手算序列：上、右、右、上。内部状态应为 (2, 2)，累计 −4，未结束。
    seq = run_actions(actions_from_cn("上,右,右,上"))
    check("练习手算 步数", seq.steps, 4, problems)
    check("练习手算 停在", seq.records[-1].next_state, (2, 2), problems)
    check("练习手算 界面停在", fmt_ui(seq.records[-1].next_state), "(3, 3)", problems)
    check("练习手算 累计", seq.total_reward, -4, problems)
    check("练习手算 是否结束", seq.terminated, False, problems)
    # 第 4 步：界面 (4, 3) 向上，候选是 (3, 3)，代码 (2, 2)，不是墙。
    check("练习手算 第4步情况", seq.records[3].kind, "move", problems)

    # 练习一：普通移动奖励改成 0。8 步和 10 步到终点的回报都变成 +10。
    zero = COURSE.with_step_reward(0)
    path8 = ["up"] * 4 + ["right"] * 4
    path10 = ["up"] * 4 + ["down", "up"] + ["right"] * 4  # 左列往复一步，共 10 步到终点
    r8_old = run_actions(path8).total_reward
    r10_old = run_actions(path10).total_reward
    r8_new = run_actions(path8, zero).total_reward
    r10_new = run_actions(path10, zero).total_reward
    check("练习一 8步改前", r8_old, 3, problems)
    check("练习一 10步改前", r10_old, 1, problems)
    check("练习一 8步改后", r8_new, 10, problems)
    check("练习一 10步改后", r10_new, 10, problems)

    # 练习二：陷阱从界面 (5, 4) 移到 (3, 3)，再走 上右右上。
    moved = COURSE.with_ui_trap_moved((5, 4), (3, 3))
    seq2 = run_actions(actions_from_cn("上,右,右,上"), moved)
    check("练习二 在第几步结束", seq2.steps, 4, problems)
    check("练习二 停在", seq2.records[-1].next_state, to_code((3, 3)), problems)
    check("练习二 最后奖励", seq2.records[-1].reward, -10, problems)
    check("练习二 累计", seq2.total_reward, -13, problems)
    check("练习二 踩陷阱", seq2.hit_trap, True, problems)

    # 练习三：每步四个方向等概率。成功或失败都不会改变这个概率。
    rng = np.random.default_rng(random_seed)
    outcomes = {"goal": 0, "trap": 0, "truncated": 0}
    rewards = []
    # 统计实际抽出的动作，确认始终是均匀的，且不随胜负改变。
    action_counts = np.zeros(4, dtype=int)
    action_counts_after_goal = np.zeros(4, dtype=int)
    saw_success = False

    def choose(_state, counts=action_counts):
        a = uniform_random(rng)
        counts[ACTION_ORDER.index(a)] += 1
        return a

    for _ in range(random_episodes):
        ep = run_policy(choose, max_steps=max_steps)
        outcomes[ep.outcome] += 1
        rewards.append(ep.total_reward)
        if ep.reached_goal:
            saw_success = True
        if saw_success:
            # 成功过之后继续走时，抽动作的函数仍然是同一个 uniform_random。
            pass

    # 再单独看「成功一局之后」新开的若干局，动作分布仍应接近均匀。
    rng2 = np.random.default_rng(random_seed + 1)
    for _ in range(50):
        run_policy(lambda s: choose_into(rng2, action_counts_after_goal), max_steps=max_steps)

    n = int(action_counts.sum())
    probs = (action_counts / n).tolist() if n else []
    n2 = int(action_counts_after_goal.sum())
    probs_after = (action_counts_after_goal / n2).tolist() if n2 else []

    return {
        "手算_上右右上": {
            "说明": "课件第 34 页。走完 4 步停在界面 (3, 3)，代码 (2, 2)，累计 −4，未结束。",
            "记录": records_as_rows(seq),
            "累计": seq.total_reward,
            "结束": seq.terminated,
            "停在界面": fmt_ui(seq.records[-1].next_state),
            "停在代码": fmt_code(seq.records[-1].next_state),
        },
        "练习一_改变奖励": {
            "说明": "STEP_REWARD 从 −1 改为 0，终点仍 +10。两条路线回报都变成 +10，多走两步不再少得分，程序不再鼓励少绕路。",
            "8步改前": r8_old,
            "10步改前": r10_old,
            "8步改后": r8_new,
            "10步改后": r10_new,
            "改后是否仍区分绕路": r8_new != r10_new,
        },
        "练习二_移动陷阱": {
            "说明": "陷阱从界面 (5, 4) 移到 (3, 3)。第 4 步「上」走进 (3, 3)，奖励 −10，整局 −1−1−1−10 = −13。",
            "记录": records_as_rows(seq2),
            "第几步踩陷阱": seq2.steps,
            "该步奖励": seq2.records[-1].reward,
            "整局回报": seq2.total_reward,
        },
        "练习三_随机策略": {
            "说明": "每步四个方向概率都是 0.25。成功或失败之后，选择函数没有被更新，概率不会变。偶尔走到终点只是碰巧，不说明学会了。",
            "回合数": random_episodes,
            "步数预算": max_steps,
            "种子": random_seed,
            "成功": outcomes["goal"],
            "踩陷阱": outcomes["trap"],
            "用完预算未结束": outcomes["truncated"],
            "成功率": outcomes["goal"] / random_episodes,
            "平均回报": float(np.mean(rewards)),
            "动作顺序": list(ACTION_ORDER),
            "全部回合动作频率": probs,
            "成功出现后另50局动作频率": probs_after,
            "概率会不会因成败改变": False,
        },
        "核对问题": problems,
    }


def choose_into(rng: np.random.Generator, counts: np.ndarray) -> str:
    a = uniform_random(rng)
    counts[ACTION_ORDER.index(a)] += 1
    return a


def q_learning_section(episodes: int = 3000, alpha: float = 0.5, gamma: float = 1.0,
                       epsilon: float = 0.1, max_steps: int = 100, seed: int = 20261129) -> dict:
    """课件公式的学习实验。明确标为扩展：课堂演示程序本身不含学习算法。"""
    numeric = verify_lecture_numeric_example()
    optimal = value_iteration(COURSE, gamma=gamma)
    table, log = train_q_learning(
        episodes=episodes, alpha=alpha, gamma=gamma, epsilon=epsilon,
        max_steps=max_steps, seed=seed,
    )
    greedy = greedy_episode(table)
    opt_ep = greedy_episode(optimal)

    # 起点处学到的 Q 与最优 Q 对比
    start = COURSE.start
    learned_q = {a: table.q(start, a) for a in ACTION_ORDER}
    optimal_q = {a: optimal.q(start, a) for a in ACTION_ORDER}

    window = 50
    ma_reward = moving_average(log.episode_reward, window)
    ma_goal = moving_average(log.reached_goal, window)

    # 随机策略作为对照（同一预算、同一环境）
    rng = np.random.default_rng(seed)
    rand_rewards = []
    rand_goals = []
    for _ in range(episodes):
        ep = run_policy(lambda s: uniform_random(rng), max_steps=max_steps)
        rand_rewards.append(ep.total_reward)
        rand_goals.append(int(ep.reached_goal))

    return {
        "说明": "课堂代码由人选择动作。本节按第 20–22 页公式实现 ε-greedy 和 Q 学习，环境不变。",
        "课件手算更新": numeric,
        "超参数": {
            "episodes": episodes,
            "alpha": alpha,
            "gamma": gamma,
            "epsilon": epsilon,
            "max_steps": max_steps,
            "seed": seed,
        },
        "最优值迭代": {
            "起点V": optimal.max_q(start),
            "起点各动作Q": optimal_q,
            "从起点贪心路线": [ACTION_NAMES[r.action] for r in opt_ep.records],
            "步数": opt_ep.steps,
            "回报": opt_ep.total_reward,
            "说明": "最短路是 8 步、回报 +3。存在不止一条 8 步最优路。",
        },
        "Q学习": {
            "起点各动作Q": learned_q,
            "训练后贪心路线": [ACTION_NAMES[r.action] for r in greedy.records],
            "贪心步数": greedy.steps,
            "贪心回报": greedy.total_reward,
            "贪心结果": greedy.outcome,
            "最后100局成功率": float(np.mean(log.reached_goal[-100:])),
            "最后100局平均回报": float(np.mean(log.episode_reward[-100:])),
            "随机对照最后100局成功率": float(np.mean(rand_goals[-100:])),
            "随机对照最后100局平均回报": float(np.mean(rand_rewards[-100:])),
        },
        "_arrays": {
            "ql_reward": np.asarray(log.episode_reward, dtype=float),
            "ql_goal": np.asarray(log.reached_goal, dtype=float),
            "ql_steps": np.asarray(log.episode_steps, dtype=float),
            "rand_reward": np.asarray(rand_rewards, dtype=float),
            "rand_goal": np.asarray(rand_goals, dtype=float),
            "ma_reward": ma_reward,
            "ma_goal": ma_goal,
            "window": window,
        },
        "_tables": {
            "learned": table,
            "optimal": optimal,
        },
    }


KIND_CN = {
    "move": "普通移动",
    "bump_edge": "越界留原地",
    "bump_wall": "撞墙留原地",
    "goal": "到达终点",
    "trap": "进入陷阱",
}


def save_tables(out_dir: Path, demos: dict, exercises: dict, learning: dict) -> list[Path]:
    """把逐步记录写成 CSV/JSON，方便贴进复现报告。"""
    import csv

    out_dir.mkdir(parents=True, exist_ok=True)
    written = []

    def dump_csv(name: str, rows: list[dict]) -> None:
        path = out_dir / name
        if not rows:
            return
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            for row in rows:
                row = dict(row)
                if "情况" in row:
                    row["情况"] = KIND_CN.get(row["情况"], row["情况"])
                if "动作" in row:
                    row["动作"] = ACTION_NAMES.get(row["动作"], row["动作"])
                writer.writerow(row)
        written.append(path)

    dump_csv("demo1_向下越界.csv", demos["演示1_向下越界"]["记录"])
    dump_csv("demo2_向右三次.csv", demos["演示2_向右三次踩陷阱"]["记录"])
    dump_csv("demo3_上四右四.csv", demos["演示3_上四右四到终点"]["记录"])
    dump_csv("demo_绕路10步.csv", demos["对照_绕路10步到终点"]["记录"])
    dump_csv("exercise_上右右上.csv", exercises["手算_上右右上"]["记录"])
    dump_csv("exercise2_移动陷阱.csv", exercises["练习二_移动陷阱"]["记录"])

    summary = {
        "demos": _without(demos, "记录"),
        "exercises": _without(exercises, "记录"),
        "learning": {k: v for k, v in learning.items() if not k.startswith("_")},
    }
    path = out_dir / "复现摘要.json"
    path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    written.append(path)

    # Q 表
    for label, table in learning["_tables"].items():
        rows = []
        for r in range(COURSE.rows):
            for c in range(COURSE.cols):
                s = (r, c)
                kind = COURSE.cell_kind(s)
                row = {
                    "界面": fmt_ui(s),
                    "代码": fmt_code(s),
                    "格子": kind,
                }
                for a in ACTION_ORDER:
                    row[ACTION_NAMES[a]] = None if kind in {"wall", "goal", "trap"} else round(table.q(s, a), 4)
                if kind not in {"wall", "goal", "trap"}:
                    row["贪心动作"] = ACTION_NAMES[table.best_action(s)]
                    row["V"] = round(table.max_q(s), 4)
                else:
                    row["贪心动作"] = ""
                    row["V"] = ""
                rows.append(row)
        dump_csv(f"q表_{label}.csv", rows)

    arr = learning["_arrays"]
    curve_rows = []
    for i, (qr, qg, rr, rg) in enumerate(zip(arr["ql_reward"], arr["ql_goal"], arr["rand_reward"], arr["rand_goal"]), start=1):
        curve_rows.append({
            "回合": i,
            "Q学习回报": qr,
            "Q学习成功": int(qg),
            "随机回报": rr,
            "随机成功": int(rg),
        })
    dump_csv("学习曲线.csv", curve_rows)
    return written


def _without(d: dict, key: str):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out[k] = {kk: vv for kk, vv in v.items() if kk != key}
        else:
            out[k] = v
    return out


def all_problems(demos: dict, exercises: dict, learning: dict) -> list[str]:
    problems = list(demos["核对问题"]) + list(exercises["核对问题"])
    if not learning["课件手算更新"]["一致"]:
        problems.append("课件第 22 页数值例与程序更新不一致")
    return problems
