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
├── experiments/                          # 五个课程实验的入口脚本
│   ├── experiment_1_schelling.py        # 实验一：Schelling 居住分离
│   ├── experiment_2_voting.py           # 实验二：表决与退火
│   ├── experiment_3_bp_network.py       # 实验三：BP 质量预测
│   ├── experiment_4_genetic_algorithm.py # 实验四：遗传算法任务分配
│   ├── experiment_5_panda_gridworld.py   # 实验五：小熊猫寻路
│   └── panda_gridworld/                 # 实验五的环境、复现、学习与界面
├── algorithms/                          # PPT 实验：BP / GA / PSO / SA
├── docs/                                # 全部文档，见 docs/README.md 文档地图
│   ├── README.md                        # 文档地图（指南 / 作业 / 课程材料导航）
│   ├── guide/                           # 使用指南（怎么运行、怎么复现）
│   ├── 课程材料/                        # 课程原始课件
│   ├── 作业一/ 作业二/ 作业三/            # 各次作业文稿、封面与配图
├── results/                             # 运行结果（可由脚本再生），见 results/README.md
├── 课设/                                # 《交通运输综合实验》课程设计（另一门课，自成体系）
├── 小熊猫走网格课堂演示/                  # 强化学习入门教学包（Tkinter 格子走，见其内 README.md）
├── 启动小熊猫寻路.cmd                     # 实验五图形界面快捷入口
├── .gitignore
└── README.md
```

作业排版用的中间渲染目录（`_cover_render/` 等）和作业检查缓存 `.report2_qa/` 保留在本地，不纳入版本库。课堂演示文件夹的构建缓存（`.ppt_build/`）与 `__pycache__/` 同样不入库。

## 快速开始

| 需求 | 文档 |
|---|---|
| 运行实验一至四 | [docs/guide/实验一至四.md](docs/guide/实验一至四.md) |
| 运行实验五（小熊猫寻路） | [docs/guide/实验五_小熊猫寻路.md](docs/guide/实验五_小熊猫寻路.md) |
| 运行 PPT 算法实验（BP/GA/PSO/SA） | [docs/guide/PPT算法实验.md](docs/guide/PPT算法实验.md) |
| 查某次作业文稿 | [docs/README.md](docs/README.md) 文档地图 → 作业一/二/三 |
| 查运行结果 | [results/README.md](results/README.md) 目录索引与再生命令 |
| 课设（交通仿真，另一门课） | [课设/README.md](课设/README.md) |

## 文档规范

- 新增文档按用途归档：运行说明→`docs/guide/`；某次作业产物→`docs/作业N/`；课程原始材料→`docs/课程材料/`；程序输出→让脚本写 `results/`。
- 命名：目录与文件用中文用途名，需排序处加 `NN_` 前缀；同文多版本加语义后缀（如 `_多种子修订`）；代码一律 `.py`，摘录用 `.md` 代码块；文件名禁空格与全角括号。
- 每份指南开头固定三行元信息（适用对象 / 对应入口 / 结果目录）；过时文档移入所在目录的 `_归档/` 并在上层 README 标注替代文档。

## 依赖

NumPy、Matplotlib、Pillow（用于 GIF）。当前 Anaconda 环境无需安装。若换用全新 Python 环境，可运行该解释器的 `-m pip install numpy matplotlib pillow`。
