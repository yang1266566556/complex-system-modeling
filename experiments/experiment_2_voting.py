"""实验二：表决与退火模型（PDF 第 14–19 页）。

九邻域（含自身）同步更新，True 票数 >= 5 时为 True。
边缘采用复制边界，与课件的截断索引一致，不是周期边界。
课件随机赋值 floor(size²/7)*4 次，重复命中使 True 比例约为 43.5%。
False 表示另一种意见，不额外引入“中立”状态。退火仅为类比，无温度参数。
"""
import argparse
import csv
from pathlib import Path

import numpy as np


def initialize(size=300, seed=42, probability=None):
    rng = np.random.default_rng(seed)
    if size < 1 or (probability is not None and not 0 <= probability <= 1):
        raise ValueError('要求 size >= 1，probability 在 [0, 1] 内')
    if probability is not None:
        return rng.random((size, size)) < probability
    # 必须使用 zeros，不能使用课件中含未初始化内存的 np.ndarray。
    grid = np.zeros((size, size), dtype=bool)
    locations = rng.integers(0, size, size=((size * size // 7) * 4, 2))
    grid[locations[:, 0], locations[:, 1]] = True
    return grid


def evolve(grid, threshold=5):
    if grid.ndim != 2 or not grid.size or not 1 <= threshold <= 9:
        raise ValueError('要求非空二维网格，threshold 为 1–9')
    padded = np.pad(grid.astype(np.uint8), 1, mode='edge')
    rows, cols = grid.shape
    votes = np.zeros(grid.shape, dtype=np.uint8)
    for dr in range(3):
        for dc in range(3):
            votes += padded[dr:dr + rows, dc:dc + cols]
    return votes >= threshold


def disagreement_edges(grid):
    """只统计真实网格内上下、左右异类相邻边，每条边计一次。"""
    return int(np.count_nonzero(grid[1:] != grid[:-1]) + np.count_nonzero(grid[:, 1:] != grid[:, :-1]))


def simulate(size=300, steps=6, seed=42, threshold=5, probability=None):
    if steps < 0 or not 1 <= threshold <= 9:
        raise ValueError('要求 steps >= 0，threshold 为 1–9')
    grid = initialize(size, seed, probability)
    states = [grid.copy()]
    history = [(0, float(grid.mean()), disagreement_edges(grid), 0)]
    for step in range(1, steps + 1):
        updated = evolve(grid, threshold)
        changed = int(np.count_nonzero(updated != grid))
        grid = updated
        states.append(grid.copy())
        history.append((step, float(grid.mean()), disagreement_edges(grid), changed))
    return states, np.asarray(history)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size', type=int, default=300)
    parser.add_argument('--steps', type=int, default=6)
    parser.add_argument('--threshold', type=int, default=5)
    parser.add_argument('--probability', type=float, help='改为逐格独立初始化，如 0.5；默认按课件重复抽样')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--show', action='store_true', default=True, help='显示演化动画（默认开启）')
    parser.add_argument('--no-show', dest='show', action='store_false', help='仅保存结果，不弹窗')
    parser.add_argument('--interval', type=int, default=600, help='动画每帧间隔，毫秒')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent.parent / 'results' / '02_voting')
    args = parser.parse_args()
    if args.interval <= 0:
        parser.error('--interval 必须大于 0')
    try:
        states, history = simulate(args.size, args.steps, args.seed, args.threshold, args.probability)
    except ValueError as exc:
        parser.error(str(exc))
    import matplotlib
    matplotlib.use('TkAgg' if args.show else 'Agg')
    import matplotlib.pyplot as plt
    from PIL import Image, ImageDraw
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    args.output.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5), layout='constrained')
    for ax, step in zip(axes[:2], [0, args.steps]):
        ax.imshow(states[step], cmap='gray_r', vmin=0, vmax=1, interpolation='nearest')
        ax.set_title(f'第 {step} 步，True 比例 {history[step, 1]:.1%}')
        ax.set_axis_off()
    axes[2].plot(history[:, 0], history[:, 1], 'o-', label='True 比例')
    axes[2].set(xlabel='同步更新步数', ylabel='True 比例', ylim=(0, 1), title='意见演化（黑色=True）')
    axes[2].grid(alpha=0.2)
    fig.savefig(args.output / 'voting.png', dpi=180)
    with (args.output / 'history.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.writer(stream)
        writer.writerow(['step', 'true_ratio', 'disagreement_edges', 'changed_cells'])
        writer.writerows(history)
    # 每帧含步数，即使状态不变，也能看清实验的迭代过程。
    frames = []
    for step, state in enumerate(states):
        pixels = Image.fromarray(np.uint8(~state) * 255).convert('RGB')
        pixels = pixels.resize((450, 450), Image.Resampling.NEAREST)
        frame = Image.new('RGB', (450, 480), 'white')
        frame.paste(pixels, (0, 30))
        ImageDraw.Draw(frame).text((10, 8), f'Step {step} | True: {state.mean():.2%}', fill='black')
        frames.append(frame)
    frames[0].save(args.output / 'evolution.gif', save_all=True, append_images=frames[1:], duration=600, loop=0)
    np.savez_compressed(args.output / 'states.npz', states=np.asarray(states), seed=args.seed,
                        threshold=args.threshold, probability=np.nan if args.probability is None else args.probability)
    print(f'True 比例：{history[0, 1]:.3%} -> {history[-1, 1]:.3%}')
    print(f'第 {args.steps} 步异类相邻边：{int(history[-1, 2])}；本步变化格子：{int(history[-1, 3])}')
    print(f'结果目录（含 GIF 动画）：{args.output.resolve()}')
    if args.show:
        from matplotlib.animation import FuncAnimation
        artist = axes[1].images[0]
        line = axes[2].lines[0]
        def update(step):
            artist.set_data(states[step])
            axes[1].set_title(f'第 {step} 步，True 比例 {history[step, 1]:.1%}')
            line.set_data(history[:step + 1, 0], history[:step + 1, 1])
            return artist, line
        animation = FuncAnimation(fig, update, frames=len(states), init_func=lambda: update(0),
                                  interval=args.interval, repeat_delay=1500, cache_frame_data=False)
        print('正在循环播放逐步表决，关闭图窗结束；--interval 可调整速度。')
        plt.show()
    plt.close(fig)


if __name__ == '__main__':
    main()
