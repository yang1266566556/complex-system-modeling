# 复杂系统建模与分析

长安大学《复杂系统建模与分析》的课程实验，以及独立整理的交通仿真案例。Python 实验可单独运行；AnyLogic 工程保留原生可编辑模型，报告与实验数据分开索引。

![仓库导览：Python 数值实验、AnyLogic 原生交通模型和可复算结果](docs/media/modeling-overview.svg)

## 从哪里开始

| 我想做什么 | 入口 | 能看到什么 |
| --- | --- | --- |
| 跑 Python 课程实验 | [实验一至四](docs/guide/实验一至四.md) · [小熊猫寻路](docs/guide/实验五_小熊猫寻路.md) | 参数、运行方式、过程图和输出文件 |
| 运行优化算法对照 | [BP、GA、PSO、SA](docs/guide/PPT算法实验.md) | 独立脚本、默认设置和结果 |
| 打开或编辑交通模型 | [AnyLogic 模型索引](anylogic/README.md) | 尚宏路—尚苑路、小寨和 T 路口的原生 ALP |
| 核对交通实验结论 | [T 型交叉口与高架多路口](anylogic/development/traffic-lab/README.md) · [交通课设资料](课设/README.md) | 两套模型入口、构建脚本、对照结果和复算 |
| 找作业、课件或结果 | [文档地图](docs/README.md) · [结果索引](results/README.md) | 指南、课程材料、作业和运行产物 |

## Python 实验

| 实验 | 入口 |
| --- | --- |
| 01 · Schelling 居住分离 | [experiment_1_schelling.py](experiments/experiment_1_schelling.py) |
| 02 · 表决与退火 | [experiment_2_voting.py](experiments/experiment_2_voting.py) |
| 03 · BP 神经网络质量预测 | [experiment_3_bp_network.py](experiments/experiment_3_bp_network.py) |
| 04 · 遗传算法任务分配 | [experiment_4_genetic_algorithm.py](experiments/experiment_4_genetic_algorithm.py) |
| 05 · 小熊猫格子世界 | [experiment_5_panda_gridworld.py](experiments/experiment_5_panda_gridworld.py) · [课堂交互演示](小熊猫走网格课堂演示/README.md) |

从仓库根目录运行。建议使用 Python 3.12；交互界面还需要 Tcl/Tk，可用 `python -m tkinter` 检查。

```bash
python -m pip install numpy matplotlib pillow
python experiments/experiment_1_schelling.py --no-show
python experiments/experiment_5_panda_gridworld.py --gui-only
```

每个实验有自己的入口，无需统一的 `main.py`。第 1 条运行命令仅保存结果，第 2 条打开交互界面。参数见各实验的 `--help`；做随机种子或参数对照时，建议为每次运行指定不同的输出目录。

![Schelling 居住分离实验的最终分布](results/01_schelling/schelling.png)

*Schelling 实验示例。图由仓库中的实验脚本生成；完整过程和数据见 [结果索引](results/README.md)。*

## AnyLogic 交通仿真

1. 在 [模型索引](anylogic/README.md) 选择一个案例，下载整个仓库或完整模型目录。
2. 用 AnyLogic 8.9.9 PLE 打开对应的 `.alp`。模型与同目录的数据和展示资源应一起保留。
3. 按案例说明运行实验，或直接复算已保存的结果：

   ```bash
   python anylogic/development/traffic-lab/recompute_summary.py
   ```

`anylogic/` 是公开精简版。尚宏路—尚苑路等公开示例使用占位展示资源与合成车流；静态检查不等于原生实跑，示例结果也不能替代原课设验收或用于现场信号部署。旧交通项目和其历史实验材料继续保存在 [课设/](课设/README.md)。

想把原生 ALP 的检查、资源迁移和运行验收流程用到别的项目？见 [AnyLogic 原生建模 Skill](https://github.com/yang1266566556/prototypes/tree/main/skills/anylogic-native-modeling)。

## 目录约定

- `experiments/` 和 `algorithms/`：可独立运行的实验与算法脚本。
- `docs/` 和 `results/`：指南、作业和实验产物，各有索引。
- `anylogic/` 和 `课设/`：公开模型、验收说明与历史交通实验。
- 实验缓存、个人配置、报告排版中间文件与私有原始素材不作为新版交付的一部分。
