# 复杂系统建模与分析

![工程蓝图风格导览：Python 数值实验与 AnyLogic 交通仿真](docs/media/readme-engineering-hero.svg)

这是一个课程实验与交通仿真案例集。它把**可编辑的 AnyLogic 路网**、**可重跑的 Python 实验**和**可复算的结果**放在同一处。选一个案例，可以先看结果，再回到模型、参数、日志或代码核对。

[交通仿真](#交通仿真) · [配时对照](#配时对照) · [快速开始](#快速开始) · [实验与文档](#实验与文档)

## 交通仿真

模型入口是 **原生 ALP**，不是用脚本代替工程文件。打开后可在 AnyLogic IDE 查看和编辑道路、车辆流程与交通信号。

![AnyLogic 中高架与地面路网的真实历史仿真画面，车辆沿道路运行且部分进口有排队](课设/07_第三层次结果_20261103/screenshots/three_d.png)

*高架与地面多路口案例的历史仿真截图，不是实地拍摄，也不是尚宏路—尚苑路公开模型。* [原生模型与复算说明](anylogic/development/traffic-lab/README.md)

- **T 型交叉口与高架多路口**：历史案例附原生工程、配时对照和运行记录。[打开案例索引](anylogic/development/traffic-lab/README.md)
- **尚宏路—尚苑路**：公开演示提供 [155 秒固定基准](anylogic/models/shangyuan-155/Shangyuan_155_Public.alp)、[155 秒绿时重分配](anylogic/models/shangyuan-155-redistributed/Shangyuan_155_Redistributed_Public.alp)和 [200 秒周期](anylogic/models/shangyuan-200/Shangyuan_200_Public.alp)。
- **小寨**：优先从 [可编辑版](anylogic/models/xiaozhai-editable/Xiaozhai_Editable.alp)开始。[模型索引](anylogic/README.md)区分现有案例、静态测试基准和不推荐运行的历史反例。

![交通仿真技术路线，从构建模型、核对运行到比较结果和说明边界](docs/media/readme-traffic-method.svg)

> **使用边界：** 尚宏路—尚苑路等公开精简模型使用展示占位资源和合成车流，不是原始课设完整交付。静态结构检查不是 IDE 运行验收，仿真结果不能作为现场配时部署依据。

## 配时对照

**T 型交叉口：耗时变短，完成车辆也变少。** 在同一 2,000 秒窗口，用五个种子配对比较 30/20 基准与 5/90 候选。已完成车辆的平均系统时间从 **102.96 秒**降到 **85.42 秒（−17.04%）**；平均完成量却从 **687.6 辆**降到 **460.4 辆（−33.04%）**。单看时间会得出过强的结论，因此不将候选评为总体更优。

![T 型交叉口五组配对。灰线连接同一种子的两套配时，深绿线为均值。上图为已完成车辆平均系统时间，下图为完成车辆数。](docs/media/readme-paired-runs.png)

*图中灰线代表五个配对种子，深绿线是各方案的种子均值。上图统计车辆创建至离开的总时间，仅计已完成车辆，不等同于信号延误。* [原始运行 CSV](课设/05_报告修订_20261102/replicate_runs.csv) · [独立复算输出](anylogic/development/traffic-lab/verified_summary.json) · [图表源码](docs/visual-sources/readme_paired_runs.R)

**高架案例另行比较。** 候选复跑中，已完成机动车平均旅程时间从 **353.10 秒**降到 **305.57 秒（−13.46%）**；有些进口的队列反而增加。它不是 T 型路口的另一组种子，也不是对最优性或稳定性的证明。[高架数据与口径](anylogic/development/traffic-lab/README.md)

## 快速开始

### 编辑或运行交通模型

1. 下载完整案例目录，**不要只拷出 ALP**；保留同目录内的相对资源。
2. 用 **AnyLogic 8.9.9 PLE** 打开选定的 `.alp`，检查模型对象并运行案例。
3. 若只想核对本页历史数据，无需启动 IDE；从仓库根目录运行：

   ```bash
   python anylogic/development/traffic-lab/recompute_summary.py
   ```

### 运行 Python 实验

建议使用 Python 3.12。在仓库根目录运行小规模 Schelling 示例；如需保留已有结果，请选用新的输出路径。

```bash
python -m pip install numpy matplotlib pillow
python experiments/experiment_1_schelling.py --n 45 --rounds 2 --seed 42 --no-show --output ./runs/schelling-smoke
```

要打开小熊猫互动界面，先确认 `python -m tkinter` 可用，再运行 `python experiments/experiment_5_panda_gridworld.py --gui-only`。各入口支持参数说明，完整用法见 [实验一至四](docs/guide/实验一至四.md)与 [格子世界](docs/guide/实验五_小熊猫寻路.md)。

## 实验与文档

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="results/01_schelling/schelling.png">
  <img src="results/01_schelling/schelling_evolution.gif" alt="Schelling 数值实验原始运行产物：观察居民分布如何从混合逐步转为分聚。" width="720">
</picture>

*从个体偏好到群体分布：Schelling 过程与结果。* [演化动画](results/01_schelling/schelling_evolution.gif) · [格子世界三次寻路](results/05_panda_gridworld/demo_三次寻路.png) · [全部输出](results/README.md)

| 模块 | 入口 |
| --- | --- |
| 个体与群体行为 | [Schelling 居住分离](experiments/experiment_1_schelling.py) · [表决与退火](experiments/experiment_2_voting.py) |
| 预测与搜索 | [BP 质量预测](experiments/experiment_3_bp_network.py) · [遗传算法任务分配](experiments/experiment_4_genetic_algorithm.py) · [BP、GA、PSO、SA 对照实验](docs/guide/PPT算法实验.md) |
| 寻路与学习 | [小熊猫格子世界](experiments/experiment_5_panda_gridworld.py) · [课堂交互演示](小熊猫走网格课堂演示/README.md) |
| 项目资料 | [文档索引](docs/README.md) · [历史交通课设](课设/README.md) · [AnyLogic 原生建模 Skill](https://github.com/yang1266566556/prototypes/tree/main/skills/anylogic-native-modeling) |

实验源代码位于 [`experiments/`](experiments) 和 [`algorithms/`](algorithms)，交通模型与验证说明见 [`anylogic/`](anylogic/README.md)，结果和参考文档分别位于 [`results/`](results/README.md) 与 [`docs/`](docs/README.md)。这是教学与研究记录，不代表道路管理部门的配时建议。
