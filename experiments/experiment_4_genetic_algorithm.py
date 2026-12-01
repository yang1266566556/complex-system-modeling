"""实验四：遗传算法任务分配（PDF 第 32–35 页）。

10 位二进制编码：0 分配给 A，1 分配给 B。两台同速机器、独立不可拆分任务。
三元锦标赛选择、单点交叉、逐位变异、保留一个精英；目标为最小化总完工时间。
额外穷举 2^10 个方案作为独立校验，不参与遗传算法搜索。
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

DURATIONS = np.array([45, 32, 26, 20, 18, 15, 12, 10, 8, 6])


def makespan(population):
    load_b = population @ DURATIONS
    load_a = DURATIONS.sum() - load_b
    return np.maximum(load_a, load_b)


def select(population, costs, rng):
    candidates = rng.integers(len(population), size=3)
    winner = candidates[np.argmin(costs[candidates])]
    return population[winner].copy()


def evolve(population, rng, crossover_rate=0.8, mutation_rate=0.05):
    costs = makespan(population)
    children = [population[np.argmin(costs)].copy()]
    while len(children) < len(population):
        first = select(population, costs, rng)
        second = select(population, costs, rng)
        if rng.random() < crossover_rate:
            cut = rng.integers(1, len(DURATIONS))
            first[cut:] = second[cut:]
        flip = rng.random(len(DURATIONS)) < mutation_rate
        first[flip] = 1 - first[flip]
        children.append(first)
    return np.asarray(children)


def solve(seed=42, population_size=24, generations=60, crossover_rate=0.8, mutation_rate=0.05, on_step=None):
    if population_size < 2 or generations < 0 or not 0 <= crossover_rate <= 1 or not 0 <= mutation_rate <= 1:
        raise ValueError('要求 population_size >= 2、generations >= 0，交叉率和变异率在 [0, 1] 内')
    rng = np.random.default_rng(seed)
    population = rng.integers(0, 2, (population_size, len(DURATIONS)))
    history = []
    for generation in range(generations + 1):
        costs = makespan(population)
        history.append((generation, int(costs.min()), float(costs.mean())))
        if on_step is not None:
            on_step(population[np.argmin(costs)].copy())
        if generation < generations:
            population = evolve(population, rng, crossover_rate, mutation_rate)
    best = population[np.argmin(makespan(population))].copy()
    return best, np.asarray(history)


def exhaustive_optimum():
    """小规模实例的精确对照；一般大规模任务不适合穷举。"""
    codes = np.arange(2 ** len(DURATIONS))[:, None]
    population = (codes >> np.arange(len(DURATIONS))) & 1
    costs = makespan(population)
    index = np.argmin(costs)
    return population[index], int(costs[index])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--population-size', type=int, default=24)
    parser.add_argument('--generations', type=int, default=60)
    parser.add_argument('--crossover-rate', type=float, default=0.8)
    parser.add_argument('--mutation-rate', type=float, default=0.05)
    parser.add_argument('--show', action='store_true', default=True, help='显示逐代搜索动画（默认开启）')
    parser.add_argument('--no-show', dest='show', action='store_false', help='仅保存结果，不弹窗')
    parser.add_argument('--interval', type=int, default=180, help='动画每帧间隔，毫秒')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent.parent / 'results' / '04_genetic_algorithm')
    args = parser.parse_args()
    if args.interval <= 0:
        parser.error('--interval 必须大于 0')
    snapshots = []
    try:
        best, history = solve(args.seed, args.population_size, args.generations, args.crossover_rate, args.mutation_rate,
                              snapshots.append if args.show else None)
    except ValueError as exc:
        parser.error(str(exc))
    baseline = np.arange(len(DURATIONS)) % 2
    baseline_loads = [int(DURATIONS[baseline == i].sum()) for i in range(2)]
    loads = [int(DURATIONS[best == i].sum()) for i in range(2)]
    exact_solution, optimum = exhaustive_optimum()
    lower_bound = int(np.ceil(DURATIONS.sum() / 2))
    reduction = (max(baseline_loads) - max(loads)) / max(baseline_loads)
    import matplotlib
    matplotlib.use('TkAgg' if args.show else 'Agg')
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    args.output.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout='constrained')
    axes[0].plot(history[:, 0], history[:, 1], label='每代最优')
    axes[0].plot(history[:, 0], history[:, 2], alpha=0.65, label='种群平均')
    axes[0].axhline(lower_bound, linestyle='--', color='gray', label=f'理论下界 {lower_bound}')
    axes[0].set(xlabel='代数', ylabel='总完工时间 / 分钟', title='遗传算法搜索过程')
    axes[0].legend()
    axes[0].grid(alpha=0.2)
    x = np.arange(2)
    for bars in [axes[1].bar(x - 0.18, baseline_loads, 0.36, label='交替分配'),
                 axes[1].bar(x + 0.18, loads, 0.36, label='遗传算法')]:
        axes[1].bar_label(bars)
    axes[1].set(xticks=x, xticklabels=['机器 A', '机器 B'], ylabel='负载 / 分钟',
                ylim=(0, max(baseline_loads + loads) * 1.25), title='机器负载对比')
    axes[1].legend()
    fig.savefig(args.output / 'genetic_algorithm.png', dpi=180)
    with (args.output / 'assignment.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.writer(stream)
        writer.writerow(['task', 'duration_minutes', 'machine'])
        for i, (duration, machine) in enumerate(zip(DURATIONS, best), 1):
            writer.writerow([i, int(duration), 'AB'[machine]])
    np.savetxt(args.output / 'history.csv', history, delimiter=',', header='generation,best_makespan,mean_makespan', comments='')
    report = dict(seed=args.seed, population_size=args.population_size, generations=args.generations,
                  crossover_rate=args.crossover_rate, mutation_rate=args.mutation_rate,
                  best_assignment=best.tolist(), loads=loads, baseline_loads=baseline_loads,
                  improvement_fraction=reduction, theoretical_lower_bound=lower_bound,
                  exact_optimum=optimum, exact_assignment=exact_solution.tolist(),
                  gap_to_optimum=max(loads) - optimum)
    (args.output / 'summary.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    for machine in range(2):
        print(f'机器 {"AB"[machine]}：任务 {(np.flatnonzero(best == machine) + 1).tolist()}，负载 {loads[machine]} 分钟')
    print(f'总完工时间：{max(baseline_loads)} -> {max(loads)} 分钟，缩短 {reduction:.1%}')
    print(f'理论下界：{lower_bound}；穷举最优：{optimum}；本次搜索差距：{max(loads) - optimum} 分钟')
    print(f'结果目录：{args.output.resolve()}')
    if args.show:
        from matplotlib.animation import FuncAnimation
        best_line, mean_line = axes[0].lines[:2]
        bars = axes[1].containers[1]
        labels = axes[1].texts[-2:]
        loads_by_generation = [[int(DURATIONS[assignment == i].sum()) for i in range(2)]
                               for assignment in snapshots]
        axes[1].set_ylim(0, max(max(baseline_loads), np.max(loads_by_generation)) * 1.25)
        def update(frame):
            best_line.set_data(history[:frame + 1, 0], history[:frame + 1, 1])
            mean_line.set_data(history[:frame + 1, 0], history[:frame + 1, 2])
            for bar, label, load in zip(bars, labels, loads_by_generation[frame]):
                bar.set_height(load)
                label.xy = (bar.get_x() + bar.get_width() / 2, load)
                label.set_text(str(load))
            axes[0].set_title(f'第 {frame} 代，最优完工时间 {int(history[frame, 1])} 分钟')
            axes[1].set_title(f'第 {frame} 代最优方案：' + ''.join(map(str, snapshots[frame])))
            return best_line, mean_line, *bars, *labels
        animation = FuncAnimation(fig, update, frames=len(snapshots), init_func=lambda: update(0),
                                  interval=args.interval, repeat_delay=1500, cache_frame_data=False)
        print('正在循环播放逐代搜索，关闭图窗结束；--interval 可调整速度。')
        plt.show()
    plt.close(fig)


if __name__ == '__main__':
    main()
