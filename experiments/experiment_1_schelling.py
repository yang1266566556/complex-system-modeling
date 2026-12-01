"""实验一：Schelling 居住分离模型（PDF 第 1–13 页）。

直接运行本文件即可；可选参数见 --help。仅依赖 NumPy、Matplotlib。
采用课件的连续坐标、非周期边界、随机单人异步更新规则，不需要 pycx。
一轮 = N 次有放回的随机居民选择；无邻居的居民不搬迁。
"""
import argparse
import csv
from pathlib import Path

import numpy as np


def neighbor_mask(positions, index, radius):
    delta = positions - positions[index]
    mask = np.sum(delta * delta, axis=1) < radius * radius
    mask[index] = False
    return mask


def measure(positions, groups, radius, threshold):
    """平均同类比例只统计有邻居者；无邻居者不计为不满意。"""
    ratios = []
    unhappy = 0
    for index in range(len(groups)):
        mask = neighbor_mask(positions, index, radius)
        if mask.any():
            ratio = np.mean(groups[mask] == groups[index])
            ratios.append(ratio)
            unhappy += int(ratio < threshold)
    return float(np.mean(ratios)) if ratios else float('nan'), unhappy


def simulate(n=1000, radius=0.1, threshold=0.5, rounds=100, seed=42, on_step=None):
    if n < 2 or radius <= 0 or not 0 <= threshold <= 1 or rounds < 0:
        raise ValueError('要求 n >= 2、radius > 0、0 <= threshold <= 1、rounds >= 0')
    rng = np.random.default_rng(seed)
    groups = rng.integers(0, 2, size=n)
    positions = rng.random((n, 2))
    initial = positions.copy()
    ratio, unhappy = measure(positions, groups, radius, threshold)
    history = [(0, ratio, unhappy, 0)]
    if on_step is not None:
        on_step(positions.copy())
    for step in range(1, rounds + 1):
        if unhappy == 0:
            break
        moves = 0
        for _ in range(n):
            index = rng.integers(n)
            mask = neighbor_mask(positions, index, radius)
            if mask.any() and np.mean(groups[mask] == groups[index]) < threshold:
                positions[index] = rng.random(2)
                moves += 1
        ratio, unhappy = measure(positions, groups, radius, threshold)
        history.append((step, ratio, unhappy, moves))
        if on_step is not None:
            on_step(positions.copy())
    return initial, positions, groups, np.asarray(history)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n', type=int, default=1000, help='居民数量')
    parser.add_argument('--radius', type=float, default=0.1)
    parser.add_argument('--threshold', type=float, default=0.5)
    parser.add_argument('--rounds', type=int, default=100, help='最大轮数，每轮 N 次随机选择')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--show', action='store_true', default=True, help='显示演化动画（默认开启）')
    parser.add_argument('--no-show', dest='show', action='store_false', help='仅保存结果，不弹窗')
    parser.add_argument('--interval', type=int, default=250, help='动画每帧间隔，毫秒')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent.parent / 'results' / '01_schelling')
    args = parser.parse_args()
    if args.interval <= 0:
        parser.error('--interval 必须大于 0')
    snapshots = []
    try:
        initial, final, groups, history = simulate(args.n, args.radius, args.threshold, args.rounds, args.seed,
                                                 snapshots.append if args.show else None)
    except ValueError as exc:
        parser.error(str(exc))

    import matplotlib
    # 独立 Tk 图窗可持续刷新，避免 PyCharm 的静态绘图面板只显示一帧。
    matplotlib.use('TkAgg' if args.show else 'Agg')
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    args.output.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), layout='constrained')
    for ax, points, title in zip(axes[:2], [initial, final], ['初始随机分布', f'第 {int(history[-1, 0])} 轮分布']):
        for group, color in [(0, '#c94646'), (1, '#293845')]:
            selected = points[groups == group]
            ax.scatter(selected[:, 0], selected[:, 1], s=8, c=color, label=f'群体 {group}')
        ax.set(xlim=(0, 1), ylim=(0, 1), title=title, xlabel='x', ylabel='y', aspect='equal')
        ax.legend(fontsize=8)
    axes[2].plot(history[:, 0], history[:, 1], label='平均同类邻居比例')
    axes[2].plot(history[:, 0], history[:, 2] / args.n, label='不满意居民比例')
    axes[2].set(xlabel='轮数（每轮 N 次随机选择）', ylabel='比例', ylim=(0, 1), title='局部偏好与空间分离')
    axes[2].legend()
    axes[2].grid(alpha=0.2)
    fig.savefig(args.output / 'schelling.png', dpi=180)
    with (args.output / 'history.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.writer(stream)
        writer.writerow(['round', 'mean_same_neighbor_ratio', 'unhappy_count', 'moves'])
        writer.writerows(history)
    np.savez_compressed(args.output / 'states.npz', initial=initial, final=final, groups=groups,
                        seed=args.seed, radius=args.radius, threshold=args.threshold)
    print(f'同类邻居比例：{history[0, 1]:.3f} -> {history[-1, 1]:.3f}')
    print(f'完成 {int(history[-1, 0])} 轮；最终不满意居民：{int(history[-1, 2])} 人')
    print('已达到全部满意状态。' if history[-1, 2] == 0 else '已达到轮数上限，尚未全部满意。')
    print(f'结果目录：{args.output.resolve()}')
    if args.show:
        from matplotlib.animation import FuncAnimation
        moving = axes[1].collections
        same_line, unhappy_line = axes[2].lines
        def update(frame):
            for group, artist in enumerate(moving):
                artist.set_offsets(snapshots[frame][groups == group])
            axes[1].set_title(f'第 {int(history[frame, 0])} 轮，不满意 {int(history[frame, 2])} 人')
            same_line.set_data(history[:frame + 1, 0], history[:frame + 1, 1])
            unhappy_line.set_data(history[:frame + 1, 0], history[:frame + 1, 2] / args.n)
            return (*moving, same_line, unhappy_line)
        animation = FuncAnimation(fig, update, frames=len(snapshots), init_func=lambda: update(0),
                                  interval=args.interval, repeat_delay=1500, cache_frame_data=False)
        print('正在循环播放逐轮演化，关闭图窗结束；--interval 可调整速度。')
        plt.show()
    plt.close(fig)


if __name__ == '__main__':
    main()
