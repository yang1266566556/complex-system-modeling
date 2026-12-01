# PPT 算法实验：BP、GA、PSO、SA

- **适用对象**：需要运行或修改 BP / GA / PSO / SA 四个 PPT 算法实验的使用者
- **对应入口**：`algorithms/BP_神经网络.py`、`algorithms/GA_遗传算法.py`、`algorithms/PSO_粒子群算法.py`、`algorithms/SA_模拟退火算法.py`
- **结果目录**：`results/ppt_algorithms/`

这一组与实验三、实验四不是同一套程序。这里的 BP 模拟公式与 `experiments/experiment_3_bp_network.py` 不同；这里的 GA 做连续函数优化，与 `experiments/experiment_4_genetic_algorithm.py` 的二进制任务分配不同。旧实验文件保留。

| 文件 | 内容 |
| --- | --- |
| `algorithms/BP_神经网络.py` | 课件的 2–6–1 网络，400 条教学模拟数据，训练 5000 轮 |
| `algorithms/GA_遗传算法.py` | 实数编码遗传算法，三人锦标赛、交叉、变异和两个精英 |
| `algorithms/PSO_粒子群算法.py` | 粒子群优化，惯性权重 0.9→0.4，速度与边界限制 |
| `algorithms/SA_模拟退火算法.py` | 镜面反射边界、Metropolis 接受准则、几何降温 |

## 运行

使用项目解释器 `D:\anaconda\python.exe`，无需 main.py。在 PyCharm 中分别右键运行，或：

```powershell
& 'D:\anaconda\python.exe' 'D:\complex system modeling\algorithms\BP_神经网络.py'
& 'D:\anaconda\python.exe' 'D:\complex system modeling\algorithms\GA_遗传算法.py'
& 'D:\anaconda\python.exe' 'D:\complex system modeling\algorithms\PSO_粒子群算法.py'
& 'D:\anaconda\python.exe' 'D:\complex system modeling\algorithms\SA_模拟退火算法.py'
```

默认计算、保存结果后，打开实际迭代记录的动画回放；关闭窗口结束。BP 回放 0、100、1000、5000 轮快照；三个优化算法最多回放 61 帧。图窗依赖 Tk 支持。

所有脚本支持 `--no-show`（只生成图片和数据，不弹窗）和 `--output`（指定结果目录）。三个优化脚本额外支持 `--gif` 导出 GIF，以及 `--function sphere / rastrigin / rosenbrock`、`--seed`、`--budget`、`--population`、`--tolerance`。具体参数见各脚本 `--help`。

## 结果

结果保存到项目根目录下 `results/ppt_algorithms/` 的对应算法文件夹，包含迭代关键帧、收敛图、CSV/JSON 数据。同参数再次运行会更新同名结果，比较不同设置时请指定不同 `--output`。

默认优化实验是 Rastrigin、种子 42、预算 3630、群体规模 30，单次运行；SA 的 `population` 仅作为记录间隔，SA 本身是单解算法。

一次已保存的运行记录为：BP MAE=0.6362088、RMSE=0.8835542；GA 最好值=5.72697445e-11；PSO=1.42108547e-14；SA=0.9949593018。三种优化算法均恰好评价 3630 次。SA 该次未达到 0.001 阈值，这与课件一致，不表示程序出错，也不应由单次实验推断算法普遍优劣。

本次 BP 模拟公式为 `80+8t+6p−10t²−7p²+4tp`，加标准差 0.6 的高斯噪声；与旧 `experiments/experiment_3_bp_network.py` 的示例公式不同。

实现复用并核对了 PPT 同目录的算法核心，整理为独立单次实验入口；依赖 NumPy、Matplotlib、Pillow。
