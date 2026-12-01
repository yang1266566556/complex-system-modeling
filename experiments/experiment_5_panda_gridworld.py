"""实验五：小熊猫寻路（强化学习入门课堂案例复现）。

对照课件《强化学习入门　小熊猫寻路》第 9–35 页，以及课堂演示文件夹里的规则。
直接运行本文件即可：先按课件把三次演示和课堂练习自动走一遍并核对数字，
再按第 20–22 页公式做一次 Q 学习对照，把表和图存到 results/05_panda_gridworld，
最后打开可点击的界面（可用 --no-show 只出结果、不弹窗）。

环境规则与课堂代码一致，但不是把那两个文件复制过来：
地图和奖励放在可替换的 MapConfig 里，练习改奖励、移陷阱时不必改全局常量；
每一步同时记录候选格子和实际停下的格子，对应课件「先算想去哪，再判断能不能进」。
Q 学习是扩展。课堂原程序由人选择动作，本身不含学习算法。

依赖：NumPy、Matplotlib；界面另需 Tkinter。项目解释器 D:\\anaconda\\python.exe 已具备。
可选参数见 --help。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from panda_gridworld.coords import ACTION_NAMES, fmt_ui  # noqa: E402
from panda_gridworld.env import COURSE  # noqa: E402
from panda_gridworld.reproduce import (  # noqa: E402
    KIND_CN,
    all_problems,
    classroom_exercises,
    lecture_demos,
    q_learning_section,
    save_tables,
)
from panda_gridworld.plots import (  # noqa: E402
    plot_demo_paths,
    plot_exercise_maps,
    plot_learning_curves,
    plot_q_maps,
    setup_font,
)


def print_rows(rows: list[dict]) -> None:
    if not rows:
        return
    headers = ["步", "原状态(界面)", "动作名", "候选(界面)", "新状态(界面)", "奖励", "累计", "情况"]
    print("  " + "  ".join(f"{h:>12s}" if False else f"{h:14s}" for h in headers))
    for row in rows:
        kind = KIND_CN.get(row["情况"], row["情况"])
        print(
            f"  {row['步']:2d}  {row['原状态(界面)']:8s}  {row['动作名']:2s}  "
            f"{row['候选(界面)']:12s}  {row['新状态(界面)']:8s}  {row['奖励']:+4d}  "
            f"{row['累计']:+4d}  {kind}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="小熊猫寻路复现实验：演示、课堂练习、Q 学习对照与界面")
    parser.add_argument("--seed", type=int, default=20261129, help="随机策略和 Q 学习的种子")
    parser.add_argument("--episodes", type=int, default=3000, help="Q 学习训练回合数")
    parser.add_argument("--alpha", type=float, default=0.5, help="学习率 α，课件手算例用 0.5")
    parser.add_argument("--gamma", type=float, default=1.0, help="折扣 γ，课件本例取 1")
    parser.add_argument("--epsilon", type=float, default=0.1, help="ε-greedy 的 ε")
    parser.add_argument("--random-episodes", type=int, default=200, help="练习三随机策略的回合数")
    parser.add_argument("--max-steps", type=int, default=100, help="随机/学习时每局步数预算，不是环境规则")
    parser.add_argument("--output", type=Path,
                        default=PROJECT_ROOT / "results" / "05_panda_gridworld",
                        help="结果目录")
    parser.add_argument("--show", dest="show", action="store_true", default=True,
                        help="算完后打开可点击界面（默认打开）")
    parser.add_argument("--no-show", dest="show", action="store_false",
                        help="只保存表和图，不打开界面")
    parser.add_argument("--gui-only", action="store_true", help="只打开界面，不重跑复现")
    args = parser.parse_args()

    if args.gui_only:
        from panda_gridworld.gui import main as gui_main
        gui_main()
        return

    print("地图（代码坐标，界面坐标 = 代码 + 1）")
    print(f"  大小 {COURSE.rows}×{COURSE.cols}，起点 {COURSE.start} / 界面 {fmt_ui(COURSE.start)}，"
          f"终点 {COURSE.goal} / 界面 {fmt_ui(COURSE.goal)}")
    print(f"  墙 {sorted(COURSE.walls)}，陷阱 {sorted(COURSE.traps)}")
    print(f"  奖励：普通/撞墙/越界 {COURSE.step_reward:+d}，终点 {COURSE.goal_reward:+d}，"
          f"陷阱 {COURSE.trap_reward:+d}；本课回报不打折扣。")
    print()

    demos = lecture_demos()
    print("一、课件三次寻路演示（第 10、16 页）")
    for key in ("演示1_向下越界", "演示2_向右三次踩陷阱", "演示3_上四右四到终点", "对照_绕路10步到终点"):
        block = demos[key]
        print(f"\n[{key}] {block['说明']}")
        print_rows(block["记录"])
        print(f"  累计 {block['累计']:+d}，结束={block.get('结束', True)}")

    exercises = classroom_exercises(
        random_episodes=args.random_episodes,
        random_seed=args.seed,
        max_steps=args.max_steps,
    )
    print("\n\n二、课堂练习（第 34–35 页）")
    for key in ("手算_上右右上", "练习一_改变奖励", "练习二_移动陷阱", "练习三_随机策略"):
        block = exercises[key]
        print(f"\n[{key}] {block['说明']}")
        if "记录" in block:
            print_rows(block["记录"])
        for k, v in block.items():
            if k in {"说明", "记录"}:
                continue
            print(f"  {k} = {v}")

    learning = q_learning_section(
        episodes=args.episodes,
        alpha=args.alpha,
        gamma=args.gamma,
        epsilon=args.epsilon,
        max_steps=args.max_steps,
        seed=args.seed,
    )
    print("\n\n三、动作价值与学习更新（第 20–22 页公式；课堂界面本身不含学习）")
    num = learning["课件手算更新"]
    print(f"  手算例：旧估计 {num['旧估计']}，目标 {num['即时奖励']:+.0f} + {num['新位置最佳估计']:.0f} = {num['目标']:.0f}，"
          f"α={num['alpha']} → 更新后 {num['更新后']}，与课件 3.5 一致={num['一致']}")
    opt = learning["最优值迭代"]
    print(f"  最优：起点 V* = {opt['起点V']:.0f}，各动作 Q* = {opt['起点各动作Q']}")
    print(f"  最优贪心路线 {' '.join(opt['从起点贪心路线'])}，{opt['步数']} 步，回报 {opt['回报']:+d}")
    ql = learning["Q学习"]
    print(f"  Q 学习超参数 {learning['超参数']}")
    print(f"  学到的起点 Q = {ql['起点各动作Q']}")
    print(f"  去掉探索后的贪心路线 {' '.join(ql['训练后贪心路线'])}，{ql['贪心步数']} 步，回报 {ql['贪心回报']:+d}，结果 {ql['贪心结果']}")
    print(f"  最后 100 局：Q 学习成功率 {ql['最后100局成功率']:.2%}、平均回报 {ql['最后100局平均回报']:.2f}；"
          f"随机策略成功率 {ql['随机对照最后100局成功率']:.2%}、平均回报 {ql['随机对照最后100局平均回报']:.2f}")

    problems = all_problems(demos, exercises, learning)
    print()
    if problems:
        print("核对未通过：")
        for item in problems:
            print("  -", item)
        raise SystemExit(1)
    print("核对通过：三次演示、绕路对照、课堂练习数字均与课件一致。")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    setup_font(plt)

    args.output.mkdir(parents=True, exist_ok=True)
    written = save_tables(args.output, demos, exercises, learning)
    written.append(plot_demo_paths(plt, args.output, demos))
    written.append(plot_exercise_maps(plt, args.output, exercises))
    written.append(plot_learning_curves(plt, args.output, learning))
    written.append(plot_q_maps(plt, args.output, learning))
    print(f"\n结果目录：{args.output.resolve()}")
    for path in written:
        print(f"  {path.name}")

    if args.show:
        print("\n打开可点击界面。关闭窗口结束。")
        from panda_gridworld.gui import main as gui_main
        gui_main()


if __name__ == "__main__":
    main()
