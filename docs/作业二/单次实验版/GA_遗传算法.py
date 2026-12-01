"""遗传算法（GA）独立上机主程序。

直接运行本文件，得到本算法的收敛图、搜索动画、逐步指标和重复实验统计。
将结果直接保存到本文件所在目录。
首次安装依赖：python -m pip install "numpy>=1.24,<3" "matplotlib>=3.9,<4" "pillow>=10,<14"
运行：python GA_遗传算法.py
可选：python GA_遗传算法.py --function sphere --no-gif

阅读顺序：0 参数 → 1 目标函数 → 2 指标记录 → 3 算法 → 4 绘图 → 5 主程序。
"""
import argparse
import csv
import json
import platform
import sys
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from pathlib import Path
from time import perf_counter
from typing import Callable

# Windows 终端或 IDE 重定向输出时，统一用 UTF-8 显示中文及 x² 等符号。
# 部分 IDE 的输出对象没有 reconfigure，此时沿用 IDE 自己的编码处理。
for output_stream in (sys.stdout, sys.stderr):
    if hasattr(output_stream, "reconfigure"):
        output_stream.reconfigure(encoding="utf-8", errors="replace")

try:
    import numpy as np
    import matplotlib
    import PIL
except ImportError as error:
    raise SystemExit(
        "缺少运行依赖，请先用当前 Python 安装：\n"
        f'"{sys.executable}" -m pip install "numpy>=1.24,<3" "matplotlib>=3.9,<4" "pillow>=10,<14"'
    ) from error

matplotlib.use("Agg")  # 直接将图表保存为文件。
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.animation import FuncAnimation, PillowWriter


# ======================================================================
# 0. 设置运行参数
# ======================================================================
ALGORITHM = "GA"
FUNCTION = "rastrigin"  # sphere 单峰 / rastrigin 多峰 / rosenbrock 谷地 / all 全部
BUDGET = 3630           # 每次函数评价次数，至少为 POPULATION 的两倍且可整除
POPULATION = 30         # PSO/GA 个体数；SA 中仅为记录间隔（SA 是单解搜索）
SEED = 42               # 首次运行种子；后续依次加 1
REPEATS = 10            # 重复次数，包含用于展示过程的第一次
TOLERANCE = 0.001       # 成功标准：历史最优值的绝对误差不超过此值
MAKE_GIF = True         # 生成搜索动画；False 时只生成静态图，运行更快

# crossover_rate：每对父代交叉概率；mutation_rate：每个基因变异概率。
# tournament_size：锦标赛人数；elite_count：精英数量。
# sigma_start/sigma_end：变异标准差与每维区间宽度之比的首末值。
# 本例使用实数编码，适用于连续函数最小化。
ALGORITHM_PARAMETERS = {
    "crossover_rate": 0.9,
    "mutation_rate": 0.2,
    "tournament_size": 3,
    "elite_count": 2,
    "sigma_start": 0.12,
    "sigma_end": 0.002
}


# ======================================================================
# 1. 目标函数与搜索边界
# ======================================================================

@dataclass(frozen=True)
class Problem:
    name: str
    title: str
    objective: Callable
    lower: np.ndarray
    upper: np.ndarray
    optimum: np.ndarray
    optimum_value: float = 0.0

    @property
    def dimension(self):
        return len(self.lower)

def sphere(x):
    """单峰碗形函数，最优点为 (0, 0)。"""
    return np.sum(np.asarray(x) ** 2, axis=-1)

def rastrigin(x):
    """多峰函数：许多局部最优点可以用来观察早熟收敛。"""
    x = np.asarray(x)
    return 10 * x.shape[-1] + np.sum(x ** 2 - 10 * np.cos(2 * np.pi * x), axis=-1)

def rosenbrock(x):
    """狭长弯曲谷地，二维最优点为 (1, 1)。"""
    x = np.asarray(x)
    return np.sum(100 * (x[..., 1:] - x[..., :-1] ** 2) ** 2
                  + (1 - x[..., :-1]) ** 2, axis=-1)

def make_problem(name="rastrigin"):
    definitions = {
        "sphere": ("Sphere 单峰函数", sphere, [-5.12, -5.12], [5.12, 5.12], [0, 0]),
        "rastrigin": ("Rastrigin 多峰函数", rastrigin, [-5.12, -5.12], [5.12, 5.12], [0, 0]),
        "rosenbrock": ("Rosenbrock 谷地函数", rosenbrock, [-2, -1], [2, 3], [1, 1]),
    }
    if name not in definitions:
        raise ValueError(f"未知函数：{name}；请选择 {list(definitions)}")
    title, function, lower, upper, optimum = definitions[name]
    return Problem(name, title, function, np.array(lower, float),
                   np.array(upper, float), np.array(optimum, float))


# ======================================================================
# 2. 函数评价与过程指标
# ======================================================================

def validate_run(budget, population, seed, tolerance):
    if not isinstance(population, int) or population < 4:
        raise ValueError("population 必须是至少为 4 的整数。")
    if not isinstance(budget, int) or budget < 2 * population or budget % population:
        raise ValueError("budget 必须是 population 的整数倍，且至少为其两倍。")
    if not isinstance(seed, int) or seed < 0:
        raise ValueError("seed 必须是非负整数。")
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("tolerance 必须为有限正数。")

class Recorder:
    def __init__(self, algorithm, problem, seed, tolerance, parameters):
        self.algorithm = algorithm
        self.problem = problem
        self.seed = seed
        self.tolerance = tolerance
        self.parameters = parameters
        self.evaluations = 0
        self.best_value = float("inf")
        self.best_position = None
        self.first_hit = None
        self.history = []
        self.snapshots = []
        self.start = perf_counter()

    def evaluate(self, positions):
        """唯一计数入口：批量评价 N 个个体就计 N 次函数评价。"""
        positions = np.atleast_2d(positions)
        values = np.asarray(self.problem.objective(positions), dtype=float)
        if values.shape != (len(positions),) or not np.all(np.isfinite(values)):
            raise ValueError("目标函数应为每个个体返回一个有限数值。")
        hits = np.flatnonzero(np.abs(values - self.problem.optimum_value) <= self.tolerance)
        if self.first_hit is None and len(hits):
            # 批量评价按行编号计数；只有整批评价结束后算法才执行下一次更新。
            self.first_hit = self.evaluations + int(hits[0]) + 1
        self.evaluations += len(values)
        best_index = int(np.argmin(values))
        if values[best_index] < self.best_value:
            self.best_value = float(values[best_index])
            self.best_position = positions[best_index].copy()
        return values

    def record(self, step, positions, values, **diagnostics):
        positions = np.atleast_2d(positions)
        # 归一化离散度：各维除以区间宽度，再算到群体中心的均方根距离。
        # SA 只有一个当前解，没有“种群多样性”，使用 None 而不是伪装成 0。
        diversity = None
        if len(positions) > 1:
            normalized = positions / (self.problem.upper - self.problem.lower)
            diversity = float(np.sqrt(np.mean((normalized - normalized.mean(axis=0)) ** 2)))
        row = {
            "step": step, "evaluations": self.evaluations,
            "best_value": self.best_value, "current_best": float(np.min(values)),
            "current_mean": float(np.mean(values)), "current_std": float(np.std(values)),
            "absolute_error": abs(self.best_value - self.problem.optimum_value),
            "distance_to_optimum": float(np.linalg.norm(self.best_position - self.problem.optimum)),
            "diversity": diversity, "elapsed_seconds": perf_counter() - self.start,
            **diagnostics,
        }
        self.history.append(row)
        self.snapshots.append({
            "positions": positions.tolist(), "best_position": self.best_position.tolist()
        })

    def finish(self):
        return {
            "algorithm": self.algorithm, "problem": self.problem.name, "seed": self.seed,
            "parameters": self.parameters, "tolerance": self.tolerance,
            "best_position": self.best_position.tolist(), "best_value": self.best_value,
            "absolute_error": abs(self.best_value - self.problem.optimum_value),
            "first_hit_evaluations": self.first_hit, "success": self.first_hit is not None,
            "evaluations": self.evaluations, "elapsed_seconds": perf_counter() - self.start,
            "history": self.history, "snapshots": self.snapshots,
        }


# ======================================================================
# 3. 遗传算法核心步骤
# ======================================================================

def tournament_select(population, values, rng, size=3):
    """随机抽取 size 个候选者，取目标值最小者；允许重复抽取。"""
    candidates = rng.integers(0, len(population), size=size)
    winner = candidates[np.argmin(values[candidates])]
    return population[winner].copy()

def optimize_ga(problem, budget=3630, population=30, seed=42, tolerance=1e-3,
             crossover_rate=0.9, mutation_rate=0.2, tournament_size=3,
             elite_count=2, sigma_start=0.12, sigma_end=0.002):
    validate_run(budget, population, seed, tolerance)
    if not 0 <= crossover_rate <= 1 or not 0 <= mutation_rate <= 1:
        raise ValueError("交叉率和变异率必须在 [0, 1] 内。")
    if not isinstance(elite_count, int) or not 0 <= elite_count < population:
        raise ValueError("elite_count 必须为非负整数，且小于种群规模。")
    if not isinstance(tournament_size, int) or tournament_size < 1:
        raise ValueError("tournament_size 必须为正整数。")
    if not np.all(np.isfinite([sigma_start, sigma_end])) or min(sigma_start, sigma_end) <= 0:
        raise ValueError("变异步长比例必须为有限正数。")
    rng = np.random.default_rng(seed)
    generations = budget // population - 1
    parameters = dict(population=population, budget=budget, generations=generations,
                      crossover_rate=crossover_rate, mutation_rate=mutation_rate,
                      tournament_size=tournament_size, elite_count=elite_count,
                      sigma_start=sigma_start, sigma_end=sigma_end)
    log = Recorder("GA", problem, seed, tolerance, parameters)
    width = problem.upper - problem.lower
    individuals = rng.uniform(problem.lower, problem.upper, (population, problem.dimension))
    values = log.evaluate(individuals)
    log.record(0, individuals, values, mutation_sigma_ratio=sigma_start)

    for generation in range(1, generations + 1):
        progress = (generation - 1) / max(generations - 1, 1)
        # 逐步缩小高斯变异的标准差，前期探索、后期细化。也可在参数文件中改为常数。
        sigma_ratio = sigma_start * (sigma_end / sigma_start) ** progress
        elite_indices = np.argsort(values)[:elite_count]
        next_generation = [individuals[i].copy() for i in elite_indices]

        while len(next_generation) < population:
            # 1. 锦标赛选择：最小化目标不需要转换为正的轮盘赌适应度。
            parent_a = tournament_select(individuals, values, rng, tournament_size)
            parent_b = tournament_select(individuals, values, rng, tournament_size)
            child_a, child_b = parent_a.copy(), parent_b.copy()

            # 2. 扩展算术交叉：系数可略超出 [0,1]，探索父代区间之外。
            if rng.random() < crossover_rate:
                alpha = rng.uniform(-0.25, 1.25, problem.dimension)
                child_a = alpha * parent_a + (1 - alpha) * parent_b
                child_b = alpha * parent_b + (1 - alpha) * parent_a

            # 3. 每个基因独立决定是否变异，不是每个个体只抽一次。
            for child in (child_a, child_b):
                mask = rng.random(problem.dimension) < mutation_rate
                perturbation = rng.normal(0, sigma_ratio, problem.dimension) * width
                child = np.clip(child + mask * perturbation, problem.lower, problem.upper)
                next_generation.append(child)
                if len(next_generation) == population:
                    break

        individuals = np.array(next_generation)
        # 重新评价全部个体（包括精英），将评价次数计入预算。
        values = log.evaluate(individuals)
        log.record(generation, individuals, values, mutation_sigma_ratio=float(sigma_ratio))
    return log.finish()


# ======================================================================
# 4. 图表、动画与统计
# ======================================================================

COLORS = {"GA": '#d97706'}

def configure_style():
    available = {font.name for font in font_manager.fontManager.ttflist}
    candidates = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "PingFang SC"]
    chinese = next((name for name in candidates if name in available), None)
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": [chinese or "DejaVu Sans"],
        "axes.unicode_minus": False, "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "#f7f9fc", "axes.facecolor": "white",
        "axes.grid": True, "grid.alpha": 0.18,
        "savefig.facecolor": "#f7f9fc", "axes.titleweight": "bold",
    })

def result_path(prefix, filename):
    """使用算法、函数和时间作为前缀，区分每次运行生成的文件。"""
    prefix = Path(prefix)
    return prefix.with_name(f"{prefix.name}_{filename}")


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")

def write_csv(path, rows):
    # utf-8-sig 使 Windows Excel 直接打开时也能正确显示中文。
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with Path(path).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def positive(values):
    """对数坐标不能显示 0；仅绘图截到 1e-16，原始数据保持不变。"""
    return np.maximum(np.asarray(values, dtype=float), 1e-16)

def draw_landscape(ax, problem):
    x = np.linspace(problem.lower[0], problem.upper[0], 140)
    y = np.linspace(problem.lower[1], problem.upper[1], 140)
    xx, yy = np.meshgrid(x, y)
    zz = problem.objective(np.stack([xx, yy], axis=-1))
    # log(1+f-f*) 只用于背景色，使狭窄谷地更易看清。
    ax.contourf(xx, yy, np.log1p(np.maximum(zz - problem.optimum_value, 0)),
                levels=24, cmap="Blues", alpha=0.85)
    ax.scatter(*problem.optimum, marker="*", color="#e11d48", s=180,
               edgecolors="white", zorder=6, label="已知最优点（评价参考）")
    ax.set(xlim=(problem.lower[0], problem.upper[0]),
           ylim=(problem.lower[1], problem.upper[1]), xlabel="x1", ylabel="x2")
    ax.set_aspect("equal", adjustable="box")

def save_dashboard(result, problem, folder):
    configure_style()
    history = result["history"]
    evaluations = [row["evaluations"] for row in history]
    series = lambda key: [row[key] for row in history]
    name = result["algorithm"]
    color = COLORS[name]
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.5), layout="constrained")
    ax = axes[0, 0]
    ax.plot(evaluations, series("current_best"),
            label="当前解目标值" if name == "SA" else "当前种群最优值", alpha=0.7)
    if name != "SA":
        ax.plot(evaluations, series("current_mean"), label="当前种群均值", alpha=0.7)
    ax.plot(evaluations, series("best_value"), color=color, linewidth=2.3, label="历史最优值")
    ax.set_title("目标函数值（越小越好）")
    ax.legend(fontsize=8)

    ax = axes[0, 1]
    ax.semilogy(evaluations, positive(series("absolute_error")), color=color)
    ax.axhline(result["tolerance"], color="#64748b", linestyle="--", label="成功阈值")
    ax.set_title("历史最优值的绝对误差")
    ax.legend(fontsize=8)
    axes[0, 2].semilogy(evaluations, positive(series("distance_to_optimum")), color=color)
    axes[0, 2].set_title("历史最优点到已知最优点的距离")

    if name == "SA":
        axes[1, 0].semilogy(evaluations, series("temperature"), color=color)
        axes[1, 0].set_title("温度（几何下降）")
        axes[1, 1].plot(evaluations, series("acceptance_rate"), label="全部提案接受率")
        axes[1, 1].plot(evaluations, series("worse_acceptance_rate"), label="更差提案接受率")
        axes[1, 1].set(ylim=(-0.03, 1.03), title="最近记录窗口的接受率")
        axes[1, 1].legend(fontsize=8)
    else:
        axes[1, 0].plot(evaluations, series("diversity"), color=color)
        axes[1, 0].set_title("种群多样性（归一化离散度）")
        diagnostic = "mean_speed" if name == "PSO" else "mutation_sigma_ratio"
        axes[1, 1].plot(evaluations, series(diagnostic), color=color)
        axes[1, 1].set_title("粒子平均速度" if name == "PSO" else "高斯变异步长 / 搜索区间宽度")

    ax = axes[1, 2]
    draw_landscape(ax, problem)
    start = np.array(result["snapshots"][0]["positions"])
    end = np.array(result["snapshots"][-1]["positions"])
    path = np.array([frame["best_position"] for frame in result["snapshots"]])
    ax.scatter(start[:, 0], start[:, 1], s=22, color="#64748b", alpha=0.65, label="初始位置")
    ax.scatter(end[:, 0], end[:, 1], s=36, color=color, edgecolors="white",
               linewidths=0.6, label="最终当前位置")
    ax.plot(path[:, 0], path[:, 1], color="#f97316", linewidth=1.5, label="历史最优点轨迹")
    ax.set_title("搜索空间与位置变化")
    ax.legend(fontsize=7, loc="upper right")
    for ax in axes.flat:
        if ax is not axes[1, 2]:
            ax.set_xlabel("累计函数评价次数")
    fig.suptitle(f"{name} · {problem.title} · seed={result['seed']} · 预算={result['evaluations']}\n"
                 "历史最优停滞不等于达到全局最优；对数图中的零误差仅显示为 1e-16", fontsize=14)
    fig.savefig(result_path(folder, "收敛过程.png"), dpi=150)
    plt.close(fig)

def save_animation(result, problem, folder):
    """最多抽取 61 帧，包含初末帧；完整逐代数据仍保存在 history.csv 中。"""
    configure_style()
    history = result["history"]
    frames = np.unique(np.linspace(0, len(history) - 1, min(61, len(history))).astype(int))
    fig, (space, curve) = plt.subplots(1, 2, figsize=(10, 4.5), layout="constrained")
    draw_landscape(space, problem)
    space.set_title("当前位置与历史最优点")
    dots = space.scatter([], [], s=40, color=COLORS[result["algorithm"]], zorder=5,
                         edgecolors="white", linewidths=0.8, label="当前位置")
    best_dot = space.scatter([], [], s=70, marker="D", color="#f97316", zorder=7,
                             edgecolors="white", linewidths=0.6, label="历史最优点")
    space.legend(fontsize=7, loc="upper right")
    evaluations = np.array([row["evaluations"] for row in history])
    errors = positive([row["absolute_error"] for row in history])
    curve.set(xlim=(0, evaluations[-1]), ylim=(min(errors.min(), result["tolerance"]) * 0.3,
                                             max(errors.max(), result["tolerance"]) * 3),
              xlabel="累计函数评价次数", ylabel="历史最优绝对误差", yscale="log")
    curve.axhline(result["tolerance"], color="#64748b", linestyle="--")
    line, = curve.plot([], [], color=COLORS[result["algorithm"]], linewidth=2)
    title = fig.suptitle("")

    def update(index):
        frame = result["snapshots"][index]
        dots.set_offsets(np.array(frame["positions"]))
        best_dot.set_offsets(np.array(frame["best_position"])[None, :])
        line.set_data(evaluations[:index + 1], errors[:index + 1])
        title.set_text(f"{result['algorithm']} · 评价 {evaluations[index]} 次 · "
                       f"最优值 {history[index]['best_value']:.5g}（抽帧回放）")
        return dots, best_dot, line, title

    animation = FuncAnimation(fig, update, frames=frames, interval=130, blit=False)
    animation.save(result_path(folder, "搜索过程.gif"), writer=PillowWriter(fps=8), dpi=90)
    plt.close(fig)

def save_run(result, problem, folder, animate=False):
    write_csv(result_path(folder, "首次运行指标.csv"), result["history"])
    write_json(result_path(folder, "首次运行结果.json"), {key: value for key, value in result.items()
                                         if key not in ("history", "snapshots")})
    write_json(result_path(folder, "搜索轨迹.json"), result["snapshots"])
    save_dashboard(result, problem, folder)
    if animate:
        save_animation(result, problem, folder)

def save_comparison(results, problem, folder, population):
    """同预算、多个种子。四分位带表示样本波动，不是置信区间。"""
    configure_style()
    details, statistics, curve_rows = [], [], []
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
    names, all_errors, success_rates, times = [], [], [], []
    for name, runs in results.items():
        names.append(name)
        errors = np.array([run["absolute_error"] for run in runs])
        elapsed = np.array([run["elapsed_seconds"] for run in runs])
        hits = [run["first_hit_evaluations"] for run in runs if run["success"]]
        all_errors.append(positive(errors))
        success_rates.append(len(hits) / len(runs))
        times.append(float(np.median(elapsed)))
        statistics.append({
            "algorithm": name, "runs": len(runs), "budget_each": runs[0]["evaluations"],
            "tolerance": runs[0]["tolerance"], "best_error": float(errors.min()),
            "mean_error": float(errors.mean()), "median_error": float(np.median(errors)),
            "sample_std_error": float(errors.std(ddof=1)) if len(errors) > 1 else None,
            "q25_error": float(np.quantile(errors, 0.25)), "q75_error": float(np.quantile(errors, 0.75)),
            "success_rate": len(hits) / len(runs),
            "median_first_hit_success_only": float(np.median(hits)) if hits else None,
            "median_seconds": float(np.median(elapsed)),
        })
        for run in runs:
            details.append({key: run[key] for key in ["algorithm", "seed", "best_value", "absolute_error",
                                                     "success", "first_hit_evaluations", "evaluations", "elapsed_seconds"]})
            write_csv(result_path(folder, f"seed{run['seed']}_逐步指标.csv"), run["history"])

        grid = np.arange(population, runs[0]["evaluations"] + 1, population)
        aligned = []
        for run in runs:
            x = np.array([row["evaluations"] for row in run["history"]])
            y = np.array([row["absolute_error"] for row in run["history"]])
            # 用截至该预算已观测到的值，不能预先引入后续的改进。
            aligned.append(y[np.searchsorted(x, grid, side="right") - 1])
        q25, median, q75 = np.quantile(np.array(aligned), [0.25, 0.5, 0.75], axis=0)
        axes[0, 0].semilogy(grid, positive(median), label=name, color=COLORS[name])
        axes[0, 0].fill_between(grid, positive(q25), positive(q75), color=COLORS[name], alpha=0.16)
        curve_rows.extend({"algorithm": name, "evaluations": int(x), "q25_error": float(a),
                           "median_error": float(b), "q75_error": float(c)}
                          for x, a, b, c in zip(grid, q25, median, q75))

    axes[0, 0].set(title="误差中位数与 25%–75% 分位带", xlabel="累计函数评价次数", ylabel="绝对误差")
    axes[0, 0].axhline(next(iter(results.values()))[0]["tolerance"], linestyle="--", color="#64748b")
    axes[0, 0].legend()
    axes[0, 1].boxplot(all_errors, tick_labels=names, showmeans=True)
    axes[0, 1].set(title="最终误差分布（零值显示为 1e-16）", yscale="log", ylabel="绝对误差")
    bars = axes[1, 0].bar(names, success_rates, color=[COLORS[name] for name in names])
    axes[1, 0].bar_label(bars, labels=[f"{value:.0%}" for value in success_rates], padding=4)
    axes[1, 0].set(title="成功率：最终误差 ≤ 指定阈值", ylim=(0, 1.15), ylabel="比例")
    axes[1, 1].bar(names, times, color=[COLORS[name] for name in names])
    axes[1, 1].set(title="运行时间中位数（含记录，不含绘图）", ylabel="秒")
    count = len(next(iter(results.values())))
    fig.suptitle(f"{problem.title} · 每算法 {count} 个种子 · 每次使用相同函数评价预算\n"
                 "结果仅说明本例与本参数；运行时间也受 Python 实现方式影响", fontsize=14)
    fig.savefig(result_path(folder, "重复运行统计.png"), dpi=150)
    plt.close(fig)
    write_csv(result_path(folder, "各次运行结果.csv"), details)
    write_csv(result_path(folder, "统计指标.csv"), statistics)
    write_csv(result_path(folder, "收敛误差分位数.csv"), curve_rows)
    write_json(result_path(folder, "统计指标.json"), statistics)
    return statistics



# ======================================================================
# 5. 执行实验并保存结果
# ======================================================================

OPTIMIZE = optimize_ga

def main(argv=None):
    """执行重复实验，将结果保存到代码所在目录。"""
    parser = argparse.ArgumentParser(description=f"{ALGORITHM} 优化程序；修改文件开头的参数。")
    parser.add_argument("--function", choices=["sphere", "rastrigin", "rosenbrock", "all"], default=FUNCTION)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--budget", type=int, default=BUDGET)
    parser.add_argument("--population", type=int, default=POPULATION)
    parser.add_argument("--runs", type=int, default=REPEATS, help="设置重复次数，包含首次运行")
    parser.add_argument("--tolerance", type=float, default=TOLERANCE)
    parser.add_argument("--gif", action=argparse.BooleanOptionalAction, default=MAKE_GIF)
    args = parser.parse_args(argv)
    try:
        validate_run(args.budget, args.population, args.seed, args.tolerance)
        if args.runs < 1:
            raise ValueError("重复次数必须至少为 1。")
    except (TypeError, ValueError) as error:
        parser.error(str(error))

    output = Path(__file__).resolve().parent
    stamp = datetime.now(timezone(timedelta(hours=8))).strftime("%Y%m%d_%H%M%S_%f")
    functions = ["sphere", "rastrigin", "rosenbrock"] if args.function == "all" else [args.function]
    for function in functions:
        problem = make_problem(function)
        prefix = output / f"{ALGORITHM}_{function}_{stamp}"
        write_json(result_path(prefix, "参数与环境.json"), {
            "algorithm": ALGORITHM, "function": function, "budget": args.budget,
            "population": args.population, "seed": args.seed, "repeats": args.runs,
            "tolerance": args.tolerance, "parameters": ALGORITHM_PARAMETERS, "gif": args.gif,
            "python": sys.version, "numpy": np.__version__,
            "matplotlib": matplotlib.__version__, "pillow": PIL.__version__,
            "platform": platform.platform(),
        })
        print(f"[{ALGORITHM}] {problem.title}：运行 {args.runs} 次，生成结果...", flush=True)
        runs = []
        for offset in range(args.runs):
            runs.append(OPTIMIZE(problem, budget=args.budget, population=args.population,
                                 seed=args.seed + offset, tolerance=args.tolerance,
                                 **ALGORITHM_PARAMETERS))
        # 保存首次运行的过程图与动画；使用全部运行计算统计指标。
        save_run(runs[0], problem, prefix, animate=args.gif)
        statistic = save_comparison({ALGORITHM: runs}, problem, prefix, args.population)[0]
        lines = [
            f"算法：{ALGORITHM}", f"目标函数：{problem.title}（最小化）",
            f"每次函数评价预算：{args.budget}",
            f"种子范围：{args.seed} 至 {args.seed + args.runs - 1}",
            f"首次运行最优点：{runs[0]['best_position']}",
            f"首次运行最优值：{runs[0]['best_value']:.10g}",
            f"最终误差均值：{statistic['mean_error']:.10g}",
            f"最终误差中位数：{statistic['median_error']:.10g}",
            f"最终误差样本标准差：{statistic['sample_std_error']}",
            f"成功率：{statistic['success_rate']:.0%}（绝对误差 ≤ {args.tolerance}）",
            f"成功运行首次达标评价次数中位数：{statistic['median_first_hit_success_only']}",
            "曲线停滞不代表达到全局最优；结合误差与重复运行结果判断。",
        ]
        result_path(prefix, "结果摘要.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines), flush=True)
        print(f"结果文件前缀：{prefix.name}_", flush=True)
    print(f"完成。结果已保存到代码所在目录：{output}", flush=True)
    return output


if __name__ == "__main__":
    main()
