# 复杂系统建模与分析

长安大学《复杂系统建模与分析》课程项目。本仓库收录可独立运行的实验程序、说明文档和结果文件，没有统一的 `main.py`。

项目目录：`D:\complex system modeling`  
远程仓库：https://github.com/yang1266566556/complex-system-modeling

## 环境

- 解释器：`D:\anaconda\python.exe`（Python 3.12，也是项目原有的 PyCharm 解释器）
- 依赖：NumPy、Matplotlib、Pillow（用于 GIF）；实验五图形界面另需 Tkinter
- 当前 Anaconda 环境无需额外安装。若换用全新 Python 环境：

```powershell
& 'D:\anaconda\python.exe' -m pip install numpy matplotlib pillow
```

Tkinter 一般已随该解释器提供，可用 `python -m tkinter` 检查。

## 目录结构

```text
.
├── experiments/                        # 五个课程实验的入口脚本
│   ├── experiment_1_schelling.py      # 实验一：Schelling 居住分离
│   ├── experiment_2_voting.py         # 实验二：表决与退火
│   ├── experiment_3_bp_network.py     # 实验三：BP 质量预测
│   ├── experiment_4_genetic_algorithm.py  # 实验四：遗传算法任务分配
│   ├── experiment_5_panda_gridworld.py    # 实验五：小熊猫寻路
│   └── panda_gridworld/               # 实验五的环境、复现、学习与界面
├── 启动小熊猫寻路.cmd                   # 实验五图形界面快捷入口（项目根目录）
├── algorithms/                        # PPT 实验：BP / GA / PSO / SA
├── docs/
│   ├── 作业一/                        # 作业一文稿、封面、实验 PDF 与结果图
│   ├── 作业二/                        # 作业二文稿、封面与单次实验版代码、结果图
│   ├── 作业三/                        # 作业三报告与封面
│   ├── 小熊猫寻路_复现说明.md
│   └── 新实验运行说明.md
├── results/                           # 运行结果（图、表、模型）
├── .gitignore
└── README.md
```

实验一至五的入口脚本集中在 `experiments/` 目录，可直接运行。作业排版用的中间渲染目录（`_cover_render/`、`_keyframe_render/`、`_optimized_render/`、`_report_render/`）和作业检查缓存 `.report2_qa/` 保留在本地，不纳入版本库。课堂演示文件夹 `小熊猫走网格课堂演示/` 现在也在项目根目录，内部未改动，暂未纳入版本库。

## 实验一至四（课程实例）

根据《实验.pdf》的四个实例实现。默认参数如下。

| 文件 | 实验 | 默认参数 |
| --- | --- | --- |
| `experiments/experiment_1_schelling.py` | Schelling 居住分离 | 1000 人，半径 0.1，满意阈值 0.5，最多 100 轮 |
| `experiments/experiment_2_voting.py` | 表决与退火 | 300×300 网格，九邻域至少 5 票，6 步 |
| `experiments/experiment_3_bp_network.py` | BP 质量预测 | 2–6–1 网络，320/80 训练测试划分，学习率 0.03，5000 轮 |
| `experiments/experiment_4_genetic_algorithm.py` | 遗传算法任务分配 | 24 个体，60 代，交叉率 0.8，变异率 0.05 |

### 运行

在 PyCharm 中右键想运行的 `.py` 文件（入口脚本在 `experiments/` 下），选择“运行”。默认计算并保存结果，然后自动打开独立窗口，循环播放实际计算记录的演化过程；关闭窗口结束运行。Schelling 展示居民逐轮搬迁，表决展示网格逐步变化，BP 展示训练误差和预测点的变化，遗传算法展示每代最优值和机器负载。

也可在 PowerShell 中分别运行（不依赖当前工作目录）：

```powershell
& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_1_schelling.py'
& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_2_voting.py'
& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_3_bp_network.py'
& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_4_genetic_algorithm.py'
```

每个文件都支持 `--help`、`--seed 42`、`--show`、`--no-show`、`--interval 毫秒` 和 `--output 路径`。动画默认开启，无需加 `--show`。`--no-show` 仅保存结果，不弹窗，适合批量运行；`--interval 500` 表示每帧停留半秒。PyCharm 可在运行配置的“参数”栏添加参数。动画使用 TkAgg 独立图窗，避免静态绘图面板无法刷新；当前 Anaconda 提供 Tk 支持。BP 每 50 轮记录一帧，并包含初始及最终状态；其他实验每轮/步/代一帧。PNG 始终保存完整运行后的最终结果。

```powershell
# 只保存结果、不弹窗
& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_1_schelling.py' --no-show

# 比较 50% 初始意见比例，以及不同的表决阈值
& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_2_voting.py' --probability 0.5 --threshold 5 --steps 20 --output 'D:\complex system modeling\results\voting_50_percent'
```

结果保存在本项目 `results` 下对应实验目录，包含 PNG 和 CSV；表决实验另有 GIF，BP 另存模型权值与标准化参数。相同参数和随机种子可重复运行；同一输出目录中的同名结果会更新。做参数对照时请使用不同 `--output`。

### 实现说明与课件差异

1. **Schelling**：使用课件代码的连续 `[0,1)²` 坐标模型，不是离散房屋网格。非周期边界，邻居距离严格小于半径，不含自身；无邻居者不移动。保留随机单人异步更新，不依赖 PyCX。一轮包含 N 次有放回随机选择，避免课件无交互版仅执行 100 次单人选择、演化不足的问题。每轮重新检查所有居民，全部满意则提前停止，否则如实报告达到轮数上限。平均同类邻居比例排除无邻居居民；所有人均无邻居时记为 NaN。
2. **表决**：修复课件 `np.ndarray` 未初始化内存的问题，改用全 False 网格。保留有放回随机赋 True：次数为 `floor(size²/7)×4`，因此实际 True 比例约 `1-exp(-4/7)=43.5%`，并非 57%。False 是另一种意见，没有第三种“中立”状态。边界采用边缘复制，符合课件截断索引；九邻域同时更新。`--probability` 可切换为逐格独立抽样。这里的“退火”是课件的模型类比，不是带降温日程的模拟退火优化。
3. **BP**：课件没有提供完整模拟数据生成公式，本文件补充可复现的教学公式：`t=(温度-180)/20`，`p=(压力-5)/2`，`质量=72+8t+4p-6t²+3tp+2sin(πp)+噪声`，噪声标准差 0.6。先划分训练/测试集，再只用训练集标准化输入和目标；原量纲评估 MAE、RMSE、R²。没有使用测试集训练或选参数。结果不必等于课件的 0.636/0.884 分。
4. **遗传算法**：使用课件原任务时间和操作规则，保留精英但不保证有限代搜索达到全局最优。另行穷举 1024 个分配做校验，不把穷举解注入种群。交替分配负载为 109/83，总时间 192 分钟，理论下界 96 分钟；打印实际搜索结果及最优差距，不硬编码课件的 97 分钟。

## 实验五：小熊猫寻路

对照课件《强化学习入门　小熊猫寻路》与课堂演示程序。入口脚本在 `experiments/` 下。逐步记录、核对数字和报告提纲见 [docs/小熊猫寻路_复现说明.md](docs/小熊猫寻路_复现说明.md)。

```powershell
# 核对课件数字、保存表和图，然后打开可点击界面
& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_5_panda_gridworld.py'

# 只核对并保存结果，不弹窗
& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_5_panda_gridworld.py' --no-show

# 只打开界面
& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_5_panda_gridworld.py' --gui-only
```

双击项目根目录的 `启动小熊猫寻路.cmd` 等于 `--gui-only`。界面操作与课堂一致：点小熊猫上下左右相邻的一格，或用方向按钮、方向键；点远处不会移动，也不扣分。

结果保存在 `results/05_panda_gridworld`。

Q 学习是对照课件第 20–22 页公式补上的扩展。课堂原程序由人选择动作，本身不含自动学习算法。写报告时不要写成课堂上本来就有。课堂演示文件夹现在在项目根目录 `小熊猫走网格课堂演示/`，内部未改动，也未纳入版本库。

## PPT 实验：BP、GA、PSO、SA

这一组与实验三、实验四不是同一套程序。这里的 BP 模拟公式与 `experiment_3_bp_network.py` 不同；这里的 GA 做连续函数优化，与 `experiment_4_genetic_algorithm.py` 的二进制任务分配不同。旧实验文件保留。更完整的说明见 [docs/新实验运行说明.md](docs/新实验运行说明.md)。

| 文件 | 内容 |
| --- | --- |
| `algorithms/BP_神经网络.py` | 课件的 2–6–1 网络，400 条教学模拟数据，训练 5000 轮 |
| `algorithms/GA_遗传算法.py` | 实数编码遗传算法，三人锦标赛、交叉、变异和两个精英 |
| `algorithms/PSO_粒子群算法.py` | 粒子群优化，惯性权重 0.9→0.4，速度与边界限制 |
| `algorithms/SA_模拟退火算法.py` | 镜面反射边界、Metropolis 接受准则、几何降温 |

```powershell
& 'D:\anaconda\python.exe' 'D:\complex system modeling\algorithms\BP_神经网络.py'
& 'D:\anaconda\python.exe' 'D:\complex system modeling\algorithms\GA_遗传算法.py'
& 'D:\anaconda\python.exe' 'D:\complex system modeling\algorithms\PSO_粒子群算法.py'
& 'D:\anaconda\python.exe' 'D:\complex system modeling\algorithms\SA_模拟退火算法.py'
```

在 PyCharm 中也可分别右键运行。默认计算、保存结果后，打开实际迭代记录的动画回放；关闭窗口结束。BP 回放 0、100、1000、5000 轮快照；三个优化算法最多回放 61 帧。所有脚本支持 `--no-show`（只生成图片和数据，不弹窗）和 `--output`（指定结果目录）。三个优化脚本额外支持 `--gif` 导出 GIF，以及 `--function sphere / rastrigin / rosenbrock`、`--seed`、`--budget`、`--population`、`--tolerance`。具体参数见各脚本 `--help`。

结果保存到项目根目录下 `results/ppt_algorithms/` 的对应算法文件夹，包含迭代关键帧、收敛图、CSV/JSON 数据。同参数再次运行会更新同名结果，比较不同设置时请指定不同 `--output`。

默认优化实验是 Rastrigin、种子 42、预算 3630、群体规模 30，单次运行；SA 的 `population` 仅作为记录间隔，SA 本身是单解算法。

一次已保存的运行记录为：BP MAE=0.6362088、RMSE=0.8835542；GA 最好值=5.72697445e-11；PSO=1.42108547e-14；SA=0.9949593018。三种优化算法均恰好评价 3630 次。SA 该次未达到 0.001 阈值，这与课件一致，不表示程序出错，也不应由单次实验推断算法普遍优劣。

本次 BP 模拟公式为 `80+8t+6p−10t²−7p²+4tp`，加标准差 0.6 的高斯噪声。

## 结果与文稿

- `results/01_schelling` … `results/05_panda_gridworld`：五个实验入口的默认输出
- `results/ppt_algorithms`：PPT 实验中 BP / GA / PSO / SA 的输出
- `results/monochrome_report`、`results/color_keyframes`：报告与演示用图
- `docs/作业一/复杂系统建模与分析_作业一_Schelling模型.docx`：作业一文稿
- `docs/作业一/`：作业一完整文稿、封面、实验 PDF 与结果图
- `docs/作业二/`：作业二文稿、封面，以及 `两次作业_BP与智能优化算法_单次实验版/` 下的代码、运行说明和结果图
- [docs/作业三/复杂系统建模与分析_作业三.docx](docs/作业三/复杂系统建模与分析_作业三.docx)：作业三《小熊猫寻路课堂练习》报告；同目录另有封面

## 依赖

NumPy、Matplotlib、Pillow（用于 GIF）。当前 Anaconda 环境无需安装。若换用全新 Python 环境，可运行该解释器的 `-m pip install numpy matplotlib pillow`。
