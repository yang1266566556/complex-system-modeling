"""运行 BP、GA、PSO、SA并输出 PPT 所用结果图、逐步记录和实验汇总。

BP 按课件重建，三个连续优化程序保持原文件内容。
运行：python 生成作业结果.py
"""
from pathlib import Path
import importlib.util
import csv
import json
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE
FIG = ROOT / "结果图"
DATA = ROOT / "运行数据"
FIG.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)
plt.rcParams.update({"font.sans-serif": ["SimHei", "Microsoft YaHei"],
                     "axes.unicode_minus": False, "font.size": 12,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.grid": False})
BLUE, RED, GREEN, ORANGE = "#1f4e79", "#cc0000", "#168476", "#d97706"
manifest = {}


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def save(name, fig):
    for ax in fig.axes:
        if ax.get_yscale() == "log":
            ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0e}"))
    fig.savefig(FIG / (name + ".png"), dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return name + ".png"


def write(name, data):
    (DATA / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")


def write_csv(name, rows):
    with (DATA / name).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)






def bp_figures():
    result = load("bp", "bp_quality_prediction.py").train()
    actual = result["actual"].ravel()
    fig, axes = plt.subplots(1, 4, figsize=(12.4, 3.15), layout="constrained")
    all_values = np.concatenate([actual] + [p.ravel() for p in result["snapshots"].values()])
    limits = [float(all_values.min()-1), float(all_values.max()+1)]
    for ax, epoch in zip(axes, [0, 100, 1000, 5000]):
        ax.scatter(actual, result["snapshots"][epoch], s=10, c=BLUE, alpha=.8)
        ax.plot(limits, limits, "--", c=RED)
        ax.set(title=f"训练 {epoch} 轮", xlabel="真实质量评分（分）", ylabel="预测质量评分（分）", xlim=limits, ylim=limits)
    process = save("03_BP_迭代预测", fig)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.7), layout="constrained")
    axes[0].plot([h["epoch"] for h in result["history"]], [h["mse"] for h in result["history"]], c=RED)
    axes[0].set(title="训练误差", xlabel="训练轮数", ylabel="训练集标准化 MSE")
    axes[1].scatter(actual, result["prediction"], s=18, c=BLUE, alpha=.8)
    limits2 = [float(actual.min()-1), float(actual.max()+1)]
    axes[1].plot(limits2, limits2, "--", c=RED)
    axes[1].set(title="测试集预测结果", xlabel="真实质量评分（分）", ylabel="预测质量评分（分）")
    charts = save("03_BP_训练与测试结果", fig)
    write("bp_summary.json", result["summary"])
    write_csv("bp_history.csv", result["history"])
    np.savez(DATA / "bp_predictions.npz", actual=result["actual"], **{f"epoch_{k}": v for k, v in result["snapshots"].items()})
    manifest["bp"] = dict(**result["summary"], process=process, results=charts)
    print("BP", result["summary"], flush=True)




def optimization_figures():
    algorithms = {"GA": "GA_遗传算法.py", "PSO": "PSO_粒子群算法.py", "SA": "SA_模拟退火算法.py"}
    colors = {"GA": ORANGE, "PSO": BLUE, "SA": GREEN}
    for name, filename in algorithms.items():
        m = load(name, filename)
        problem = m.make_problem("rastrigin")
        first = m.OPTIMIZE(problem, budget=3630, population=30, seed=42,
                           tolerance=.001, **m.ALGORITHM_PARAMETERS)
        assert first["evaluations"] == 3630
        write(f"{name}_rastrigin_seed42_full.json", first)
        write_csv(f"{name}_rastrigin_seed42_history.csv", first["history"])
        history = first["history"]
        fig, axes = plt.subplots(1, 4, figsize=(12.4, 3.15), layout="constrained")
        x = np.linspace(-5.12, 5.12, 140)
        xx, yy = np.meshgrid(x, x)
        zz = problem.objective(np.stack([xx, yy], axis=-1))
        targets = [30, 330, 1530, 3630] if name != "SA" else [1, 300, 1500, 3630]
        for ax, target in zip(axes, targets):
            i = int(np.argmin([abs(h["evaluations"]-target) for h in history]))
            snap, row = first["snapshots"][i], history[i]
            positions = np.asarray(snap["positions"])
            best = np.asarray(snap["best_position"])
            ax.contourf(xx, yy, np.log1p(zz), levels=18, cmap="Blues", alpha=.65)
            ax.scatter(positions[:, 0], positions[:, 1], s=17 if name != "SA" else 35, c=colors[name], edgecolor="white", lw=.4)
            ax.scatter(*best, marker="x", c=RED, s=45)
            ax.scatter(0, 0, marker="*", s=60, c="black")
            ax.set(xlabel="x1", ylabel="x2", title=f"评价 {row['evaluations']} 次\n最好值 {row['best_value']:.3g}", xlim=(-5.12, 5.12), ylim=(-5.12, 5.12))
            ax.set_aspect("equal")
        process = save(f"{name}_搜索迭代过程", fig)
        fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.7), layout="constrained")
        ev = [h["evaluations"] for h in history]
        axes[0].semilogy(ev, np.maximum([h["absolute_error"] for h in history], 1e-16), c=colors[name], lw=2)
        axes[0].axhline(.001, c=RED, ls="--", label="成功阈值 0.001")
        axes[0].set(title="历史最好误差", xlabel="累计函数评价次数", ylabel="目标值绝对误差（对数坐标）")
        axes[0].legend(fontsize=10)
        diagnostic = "mutation_sigma_ratio" if name == "GA" else "mean_speed" if name == "PSO" else "temperature"
        axes[1].plot(ev, [h[diagnostic] for h in history], c=colors[name], lw=2)
        axes[1].set(title={"GA":"变异尺度逐步减小", "PSO":"粒子平均速度", "SA":"温度按几何计划下降"}[name],
                    xlabel="累计函数评价次数", ylabel={"GA":"变异标准差 / 区间宽度", "PSO":"平均速度（坐标单位/轮）", "SA":"温度"}[name])
        charts = save(f"{name}_收敛与过程指标", fig)
        summary = {k:v for k,v in first.items() if k not in ["history", "snapshots"]}
        manifest[name.lower()] = dict(first=summary, process=process, results=charts)
        print(name, summary, flush=True)


if __name__ == "__main__":
    bp_figures()
    optimization_figures()
    write("实验汇总.json", manifest)
    print("全部结果图与运行数据已保存到", ROOT, flush=True)
