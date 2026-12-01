"""复现报告用图。每张图都有标题、轴标签；有多条曲线时有图例。"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

from .coords import ACTION_NAMES, ACTION_ORDER, fmt_ui
from .env import COURSE, MapConfig
from .learn import QTable, moving_average


def setup_font(plt) -> None:
    plt.rcParams["font.sans-serif"] = [
        "Microsoft YaHei",
        "Microsoft YaHei UI",
        "SimHei",
        "Noto Sans CJK SC",
        "Noto Serif CJK SC",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False


def draw_map(ax, config: MapConfig | None = None, path=None, title: str = "小熊猫寻路地图"):
    """画 5×5 地图。path 是代码坐标列表（含起点）。行号向下，与课件一致。"""
    cfg = config or COURSE
    ax.set_xlim(-0.5, cfg.cols - 0.5)
    ax.set_ylim(cfg.rows - 0.5, -0.5)  # 行号从上往下
    ax.set_aspect("equal")
    ax.set_xticks(range(cfg.cols))
    ax.set_yticks(range(cfg.rows))
    ax.set_xticklabels([str(c + 1) for c in range(cfg.cols)])
    ax.set_yticklabels([str(r + 1) for r in range(cfg.rows)])
    ax.set_xlabel("列（界面编号，从 1 开始）")
    ax.set_ylabel("行（界面编号，从 1 开始，向下增大）")
    ax.set_title(title)
    colors = {
        "empty": "#F4F7FB",
        "start": "#E7F1FC",
        "goal": "#E1F2E9",
        "trap": "#FCECEE",
        "wall": "#E5EBF2",
    }
    labels = {"start": "起点", "goal": "终点", "trap": "陷阱", "wall": "墙"}
    for r in range(cfg.rows):
        for c in range(cfg.cols):
            kind = cfg.cell_kind((r, c))
            ax.add_patch(Rectangle(
                (c - 0.5, r - 0.5), 1, 1,
                facecolor=colors[kind], edgecolor="#C5D0DC", linewidth=1,
            ))
            if kind in labels:
                ax.text(c, r + 0.32, labels[kind], ha="center", va="center", fontsize=8, color="#596B81")
            ax.text(c, r - 0.34, fmt_ui((r, c)), ha="center", va="center", fontsize=7, color="#8A97A8")
    if path:
        xs = [p[1] for p in path]
        ys = [p[0] for p in path]
        ax.plot(xs, ys, "-o", color="#247C76", linewidth=2, markersize=6, label="实际走过的格子")
        ax.annotate("起", (xs[0], ys[0]), textcoords="offset points", xytext=(8, -12), color="#247C76")
        ax.legend(loc="upper left", fontsize=8)
    ax.set_xlim(-0.5, cfg.cols - 0.5)
    ax.set_ylim(cfg.rows - 0.5, -0.5)


def plot_demo_paths(plt, out_dir: Path, demos: dict) -> Path:
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.4), layout="constrained")
    specs = [
        ("演示1_向下越界", "演示 1：向下越界，留在原地，−1"),
        ("演示2_向右三次踩陷阱", "演示 2：向右三次，累计 −12"),
        ("演示3_上四右四到终点", "演示 3：上四右四，累计 +3"),
    ]
    for ax, (key, title) in zip(axes, specs):
        rows = demos[key]["记录"]
        path = [_parse_code(rows[0]["原状态(代码)"])] + [_parse_code(r["新状态(代码)"]) for r in rows]
        draw_map(ax, path=path, title=title)
        ax.set_xlabel("列（界面编号，从 1 开始）")
    path = out_dir / "demo_三次寻路.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def plot_exercise_maps(plt, out_dir: Path, exercises: dict) -> Path:
    from .env import COURSE

    fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.4), layout="constrained")
    rows = exercises["手算_上右右上"]["记录"]
    path = [_parse_code(rows[0]["原状态(代码)"])] + [_parse_code(r["新状态(代码)"]) for r in rows]
    draw_map(axes[0], path=path, title="课堂练习：上 → 右 → 右 → 上，累计 −4")

    moved = COURSE.with_ui_trap_moved((5, 4), (3, 3))
    rows = exercises["练习二_移动陷阱"]["记录"]
    path = [_parse_code(rows[0]["原状态(代码)"])] + [_parse_code(r["新状态(代码)"]) for r in rows]
    draw_map(axes[1], config=moved, path=path, title="练习二：陷阱移到 (3, 3)，第 4 步 −10")
    path = out_dir / "exercise_课堂练习.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def _parse_code(text: str) -> tuple[int, int]:
    r, c = text.split(",")
    return int(r), int(c)


def plot_learning_curves(plt, out_dir: Path, learning: dict) -> Path:
    arr = learning["_arrays"]
    window = int(arr["window"])
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.3), layout="constrained")

    ep = np.arange(1, len(arr["ql_reward"]) + 1)
    ax = axes[0]
    ax.plot(ep, arr["rand_reward"], color="#C5D0DC", linewidth=0.6, label="随机策略 单局回报")
    ax.plot(ep, arr["ql_reward"], color="#A9D4CE", linewidth=0.6, label="Q 学习 单局回报（含探索）")
    if len(arr["ql_reward"]) >= 2:
        ma_q = moving_average(arr["ql_reward"], window)
        ma_r = moving_average(arr["rand_reward"], window)
        ep_ma = np.arange(window, window + len(ma_q))
        ax.plot(ep_ma, ma_r, color="#596B81", linewidth=2, label=f"随机策略 {window} 局滑动平均")
        ax.plot(ep_ma, ma_q, color="#247C76", linewidth=2, label=f"Q 学习 {window} 局滑动平均")
    ax.axhline(3, color="#C45C26", linestyle="--", linewidth=1, label="最优回报 +3")
    ax.set_title("回报随训练回合的变化")
    ax.set_xlabel("回合")
    ax.set_ylabel("整局回报 G0（各步即时奖励之和）")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.25)

    ax = axes[1]
    ma_qg = moving_average(arr["ql_goal"], window)
    ma_rg = moving_average(arr["rand_goal"], window)
    ep_ma = np.arange(window, window + len(ma_qg))
    ax.plot(ep_ma, ma_rg, color="#596B81", linewidth=2, label=f"随机策略 {window} 局成功率")
    ax.plot(ep_ma, ma_qg, color="#247C76", linewidth=2, label=f"Q 学习 {window} 局成功率")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title("到达终点的比例")
    ax.set_xlabel("回合")
    ax.set_ylabel("成功率")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.25)

    fig.suptitle("同一环境：随机策略不会因成败改变概率；Q 学习会用反馈修正 Q 值", fontsize=11)
    path = out_dir / "learning_学习曲线.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def plot_q_maps(plt, out_dir: Path, learning: dict) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 5.0), layout="constrained")
    titles = {"optimal": "价值迭代得到的最优 Q*（标准答案）", "learned": "Q 学习结束后的贪心策略"}
    for ax, key in zip(axes, ["optimal", "learned"]):
        _draw_q(ax, learning["_tables"][key], titles[key])
    path = out_dir / "q_策略与价值.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def _draw_q(ax, table: QTable, title: str) -> None:
    cfg = table.config
    V = np.full((cfg.rows, cfg.cols), np.nan)
    for r in range(cfg.rows):
        for c in range(cfg.cols):
            kind = cfg.cell_kind((r, c))
            if kind in {"wall", "goal", "trap"}:
                continue
            V[r, c] = table.max_q((r, c))
    ax.imshow(V, cmap="YlGn", origin="upper")
    ax.set_xticks(range(cfg.cols))
    ax.set_yticks(range(cfg.rows))
    ax.set_xticklabels([str(c + 1) for c in range(cfg.cols)])
    ax.set_yticklabels([str(r + 1) for r in range(cfg.rows)])
    ax.set_xlabel("列（界面编号）")
    ax.set_ylabel("行（界面编号）")
    ax.set_title(title)
    arrows = {"up": (0, -0.32), "down": (0, 0.32), "left": (-0.32, 0), "right": (0.32, 0)}
    for r in range(cfg.rows):
        for c in range(cfg.cols):
            s = (r, c)
            kind = cfg.cell_kind(s)
            if kind == "wall":
                ax.add_patch(Rectangle((c - 0.5, r - 0.5), 1, 1, facecolor="#E5EBF2", edgecolor="#C5D0DC"))
                ax.text(c, r, "墙", ha="center", va="center", fontsize=9, color="#596B81")
            elif kind == "trap":
                ax.add_patch(Rectangle((c - 0.5, r - 0.5), 1, 1, facecolor="#FCECEE", edgecolor="#C5D0DC"))
                ax.text(c, r, "陷阱", ha="center", va="center", fontsize=9, color="#A54456")
            elif kind == "goal":
                ax.add_patch(Rectangle((c - 0.5, r - 0.5), 1, 1, facecolor="#E1F2E9", edgecolor="#C5D0DC"))
                ax.text(c, r, "终点", ha="center", va="center", fontsize=9, color="#247752")
            else:
                ax.text(c, r + 0.28, f"{V[r, c]:.1f}", ha="center", va="center", fontsize=8, color="#203047")
                a = table.best_action(s)
                dx, dy = arrows[a]
                ax.annotate("", xy=(c + dx, r + dy), xytext=(c, r - 0.05),
                            arrowprops=dict(arrowstyle="->", color="#247C76", lw=1.6))
    # imshow 的 colorbar 表示 V = max Q
    cbar = ax.figure.colorbar(ax.images[0], ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("状态价值 V(s) = max Q(s, a)")
