# 复杂系统建模与分析

![项目导览：数值实验、AnyLogic 原生交通模型及其复现入口](docs/media/modeling-overview.svg)

长安大学《复杂系统建模与分析》课程实验与交通仿真案例集。Python 实验各自有独立入口；交通工程以 AnyLogic 原生 **ALP** 交付，可在 IDE 中查看和编辑模型对象。

[数值实验](#python-数值实验) · [交通模型](#anylogic-交通仿真) · [成果预览](#成果预览) · [文档地图](docs/README.md)

## 成果预览

<table>
  <tr>
    <th width="50%">Schelling：局部偏好如何形成分聚</th>
    <th width="50%">格子世界：小熊猫的三次寻路</th>
  </tr>
  <tr>
    <td><a href="results/01_schelling/schelling.png"><img src="results/01_schelling/schelling.png" width="430" alt="Schelling 居住分离实验最终分布"></a></td>
    <td><a href="results/05_panda_gridworld/demo_三次寻路.png"><img src="results/05_panda_gridworld/demo_三次寻路.png" width="430" alt="小熊猫格子世界三次寻路的路径对照"></a></td>
  </tr>
</table>

以上为仓库脚本的实际输出。还可查看 [Schelling 演化动画](results/01_schelling/schelling_evolution.gif)、[格子世界学习曲线](results/05_panda_gridworld/learning_学习曲线.png)和[完整结果索引](results/README.md)。

## 实验是如何组织的

```mermaid
flowchart LR
    Q["选择问题"] --> P["Python：参数与随机种子"]
    Q --> A["AnyLogic：路网、信号与输入"]
    P --> E["独立脚本运行"]
    A --> G["IDE 打开、检查与运行"]
    E --> F["过程曲线、图表与数据"]
    G --> K["按案例复核日志与对照结果"]
    classDef stem fill:#1e3a5f,color:#ffffff,stroke:#44658f
    classDef python fill:#d9f4ee,color:#143d35,stroke:#319c84
    classDef traffic fill:#e8edff,color:#263866,stroke:#738ac8
    class Q stem
    class P,E,F python
    class A,G,K traffic
```

## Python 数值实验

| 实验 | 研究对象 | 运行入口 |
| --- | --- | --- |
| 01 · Schelling | 居住偏好与空间分离 | [experiment_1_schelling.py](experiments/experiment_1_schelling.py) |
| 02 · 表决与退火 | 群体意见演化 | [experiment_2_voting.py](experiments/experiment_2_voting.py) |
| 03 · BP 神经网络 | 质量预测 | [experiment_3_bp_network.py](experiments/experiment_3_bp_network.py) |
| 04 · 遗传算法 | 任务分配 | [experiment_4_genetic_algorithm.py](experiments/experiment_4_genetic_algorithm.py) |
| 05 · 小熊猫格子世界 | 寻路、策略与价值 | [experiment_5_panda_gridworld.py](experiments/experiment_5_panda_gridworld.py) · [课堂交互演示](小熊猫走网格课堂演示/README.md) |

从仓库根目录运行。建议使用 Python 3.12；交互界面需要 Tcl/Tk（可用 `python -m tkinter` 检查）。

```bash
python -m pip install numpy matplotlib pillow
python experiments/experiment_1_schelling.py --no-show
python experiments/experiment_5_panda_gridworld.py --gui-only
```

第一个实验命令只保存结果，第二个启动交互界面。不同参数和随机种子的输出建议分目录保存。详细参数见 [实验一至四](docs/guide/实验一至四.md)、[格子世界指南](docs/guide/实验五_小熊猫寻路.md)和 [BP、GA、PSO、SA 对照实验](docs/guide/PPT算法实验.md)。

## AnyLogic 交通仿真

| 案例 | 推荐入口 |
| --- | --- |
| 尚宏路—尚苑路 | [155 秒固定基准](anylogic/models/shangyuan-155/Shangyuan_155_Public.alp) · [155 秒重分配](anylogic/models/shangyuan-155-redistributed/Shangyuan_155_Redistributed_Public.alp) · [200 秒周期](anylogic/models/shangyuan-200/Shangyuan_200_Public.alp) |
| 小寨 | [可编辑模型](anylogic/models/xiaozhai-editable/Xiaozhai_Editable.alp) · [版本关系与验证状态](anylogic/README.md) |
| T 型交叉口与高架多路口 | [原生模型、构建与结果复算](anylogic/development/traffic-lab/README.md) · [历史交通课设](课设/README.md) |

1. 下载完整模型目录，**不要只拷出 ALP**；模型的相对资源需随目录一起保留。
2. 使用 **AnyLogic 8.9.9 PLE** 打开对应入口，在 IDE 中检查对象、构建并运行；各版本限制见 [模型索引](anylogic/README.md)。
3. 复算已有 T 型路口和高架案例的汇总结果时，可运行 `python anylogic/development/traffic-lab/recompute_summary.py`；这不是重跑原生模型。

> `anylogic/` 为公开精简版，相关公开交通案例使用占位展示资源与演示用合成车流。静态结构检查不等于原生实跑；仓库的案例结果不是现场配时部署依据。

## 仓库地图

| 路径 | 内容 |
| --- | --- |
| [`experiments/`](experiments) · [`algorithms/`](algorithms) | 独立实验与算法 |
| [`docs/`](docs/README.md) · [`results/`](results/README.md) | 课程材料、操作指南与实验产物 |
| [`anylogic/`](anylogic/README.md) · [`课设/`](课设/README.md) | 公开模型、验证说明与历史实验 |

需要把 ALP 检查、资源迁移与 IDE 验收应用到其他项目？见 [AnyLogic 原生建模 Skill](https://github.com/yang1266566556/prototypes/tree/main/skills/anylogic-native-modeling)。
