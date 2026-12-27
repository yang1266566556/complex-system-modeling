<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/media/hero-light.svg" />
  <img src="docs/media/hero-light.svg" width="100%" alt="复杂系统建模与分析：从微观规则到宏观涌现的双轨实验图谱" />
</picture>

<p>
  <a href="#-双轨实验速览">双轨速览</a> ·
  <a href="#-30-秒快速上手">快速上手</a> ·
  <a href="#-轨一从局部规则到全局涌现python-数值与智能算法">涌现与智能算法</a> ·
  <a href="#-轨二城市微观交通仿真与单指标幻觉anylogic">微观交通仿真</a> ·
  <a href="#-仓库全景结构">仓库结构</a> ·
  <a href="docs/README.md">文档中心</a> ·
  <a href="results/README.md">结果画廊</a>
</p>

</div>

---

## 🧭 双轨实验速览

为什么个体仅要求“身边一半邻居与自己同类”，整座城市却会自发割裂成高度隔离的聚落？为什么路口已通行车辆的平均耗时缩短了 **17%**，新信号配时方案却反而造成了更严重的滞留？

本仓库围绕 **“微观局部规则如何塑造宏观系统行为”** 这一核心命题，将《复杂系统建模与分析》与《交通运输综合实验》整合为两条可独立运行、可交叉印证的实验轨道：

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🔬 轨一 · 涌现、智能优化与强化学习</h3>
      <p>基于纯 Python 科学计算栈与零第三方依赖的 Tkinter 图形界面，从零实现个体空间自组织、启发式全局搜索与表格型强化学习。</p>
      <ul>
        <li><b>空间涌现</b>：<a href="experiments/experiment_1_schelling.py">Schelling 居住分离</a> · <a href="experiments/experiment_2_voting.py">九邻域多数表决演化</a></li>
        <li><b>预测与组合优化</b>：<a href="experiments/experiment_3_bp_network.py">BP 质量预测</a> · <a href="experiments/experiment_4_genetic_algorithm.py">遗传算法双机均衡</a></li>
        <li><b>同预算算法基准</b>：<a href="docs/guide/PPT算法实验.md">BP / GA / PSO / SA 四算法横向对照</a></li>
        <li><b>强化学习与课堂交互</b>：<a href="experiments/experiment_5_panda_gridworld.py">小熊猫 Q-Learning</a> · <a href="小熊猫走网格课堂演示/README.md">课堂演示包</a></li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🚦 轨二 · AnyLogic 微观交通流与配时审计</h3>
      <p>全部以 <b>AnyLogic 8.9.9 原生 <code>.alp</code> 工程</b>交付（可在 IDE 直接编辑道路几何、车流逻辑与信号相位），配套多种子统计复算与结构校验工具。</p>
      <ul>
        <li><b>多方案信号对照</b>：<a href="anylogic/models/shangyuan-155/Shangyuan_155_Public.alp">尚宏路 155s 基准</a> · <a href="anylogic/models/shangyuan-155-redistributed/Shangyuan_155_Redistributed_Public.alp">绿时重分配</a> · <a href="anylogic/models/shangyuan-200/Shangyuan_200_Public.alp">200s 周期</a></li>
        <li><b>商圈路网演进</b>：<a href="anylogic/models/xiaozhai-editable/Xiaozhai_Editable.alp">小寨可编辑路网</a> · <a href="anylogic/README.md">模型版本与反例索引</a></li>
        <li><b>多种子实证课设</b>：<a href="anylogic/development/traffic-lab/README.md">T 型交叉口 &amp; 高架多路口三维立交</a></li>
        <li><b>原生建模工具链</b>：<a href="anylogic/skills/anylogic-native-modeling/SKILL.md"><code>anylogic-native-modeling</code> 校验 Skill</a></li>
      </ul>
    </td>
  </tr>
</table>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/atlas-map-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/media/atlas-map-light.svg" />
  <img src="docs/media/atlas-map-light.svg" width="100%" alt="双轨实验组织与可复算流水线" />
</picture>

---

## ⚡ 30 秒快速上手

### 1. 运行 Python 数值实验与算法基准（推荐 Python 3.12）

```bash
# 安装轻量科学计算依赖（NumPy / Matplotlib / Pillow）
python -m pip install -r requirements.txt

# 运行 Schelling 居住分离实验（指定独立输出目录，不覆盖归档结果）
python experiments/experiment_1_schelling.py --n 450 --rounds 30 --seed 42 --no-show --output ./runs/schelling-demo

# 运行同预算多峰函数优化实验（可选 sphere / rastrigin / rosenbrock）
python algorithms/PSO_粒子群算法.py --function rastrigin --seed 42 --no-show --output ./runs/pso-demo
```

### 2. 启动小熊猫强化学习互动桌面程序

无需安装 Gym 或 Pygame，仅依赖 Python 标准库 `tkinter`（Windows 下可直接双击根目录 [`启动小熊猫寻路.cmd`](启动小熊猫寻路.cmd)）：

```bash
# 打开 DPI 自适应高清网格寻路界面（支持鼠标点击相邻格、方向键与实时回报记录）
python experiments/experiment_5_panda_gridworld.py --gui-only
```

### 3. 打开 AnyLogic 交通工程或免 IDE 核验统计结论

- **编辑与仿真运行**：保留模型所在文件夹的完整相对资源（`3d/`、占位贴图与流量表），使用 **AnyLogic 8.9.9 PLE** 打开对应的 `.alp` 工程。
- **零 IDE 一键复算配对实验数据**：在仓库根目录直接运行纯 Python 核验脚本，复核 T 型路口与高架立交的历史运行 CSV：

```bash
python anylogic/development/traffic-lab/recompute_summary.py
```

---

## 🔬 轨一：从局部规则到全局涌现（Python 数值与智能算法）

本轨覆盖从**无中心控制的空间自组织**到**有明确目标函数的智能搜索与序贯决策**。所有脚本默认内置 Tkinter 动态演化回放，亦可通过 `--no-show` 批量导出高清图版与结构化指标。

<table>
  <tr>
    <th width="50%">Schelling 模型：温和偏好（θ = 0.5）涌现高度空间隔离</th>
    <th width="50%">小熊猫 5×5 格子世界：价值迭代最优解 Q* vs Q-Learning 策略</th>
  </tr>
  <tr>
    <td align="center">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="results/01_schelling/schelling.png" />
        <img src="results/01_schelling/schelling_evolution.gif" width="100%" alt="Schelling 居住分离动态演化过程" />
      </picture>
    </td>
    <td align="center">
      <img src="results/05_panda_gridworld/q_策略与价值.png" width="100%" alt="价值迭代最优 Q* 与 Q-Learning 收敛后的贪心策略对比" />
    </td>
  </tr>
  <tr>
    <td><sub>1,000 名个体在连续 <code>[0,1)²</code> 空间异步搬迁，同类邻居占比由随机初态 <b>~50%</b> 攀升至 <b>92%+</b> 后达到全局满意均衡 · <a href="results/01_schelling/schelling.png">查看三联静态图</a></sub></td>
    <td><sub>3,000 幕 ε-greedy Q-Learning 在无先验地图模型下准确避开三处 <code>-10</code> 陷阱，收敛出 8 步 <code>+3</code> 最优路径，成功率由随机策略 <b>6%</b> 跃升至 <b>94%</b> · <a href="results/05_panda_gridworld/demo_三次寻路.png">三次寻路对照</a></sub></td>
  </tr>
</table>

### 实验模块与实测核心结果

| 模块编号与主题 | 核心机制与实验设定 | 归档实测指标（固定种子可复现） | 源码入口与结果归档 |
| :--- | :--- | :--- | :--- |
| **Exp 01 · Schelling 居住分离** | 连续 `[0,1)²` 坐标、`N=1000`、邻域半径 `0.1`、满意阈值 `0.5`、单人异步更新 | 第 31 轮全员满意收敛；平均同类邻居比例从 **50.0% → 92.4%**，不满意比例归零 | [脚本](experiments/experiment_1_schelling.py) · [图与历史](results/01_schelling/) |
| **Exp 02 · 表决与九邻域演化** | `300×300` 网格、含自身九邻域 `≥5` 票同步演化、边缘复制边界 | 修正有放回初始化密度（实测初态 `43.6%`），6 步同步演化后平滑收敛至 **22.6%** 团块斑图 | [脚本](experiments/experiment_2_voting.py) · [演化 GIF](results/02_voting/evolution.gif) |
| **Exp 03 · BP 神经网络预测** | `2–6–1` 结构、320/80 严格训练测试划分、仅用训练集参数标准化 | 5,000 轮训练后原量纲测试集 **MAE = 0.560**、**RMSE = 0.720**、**R² = 0.9866** | [脚本](experiments/experiment_3_bp_network.py) · [指标 JSON](results/03_bp_network/metrics.json) |
| **Exp 04 · 遗传算法任务分配** | 10 项任务双机负载均衡、种群 24 × 60 代、精英保留 + 1,024 穷举独立校验 | 将交替分配的 `109 / 83 min` 优化至 **96 / 96 min**（完工时间缩短 **11.93%**，最优间隙 **0**） | [脚本](experiments/experiment_4_genetic_algorithm.py) · [负载对比图](results/04_genetic_algorithm/genetic_algorithm.png) |
| **Exp 05 · 小熊猫格子世界** | `5×5` 含墙/陷阱网格、精确值迭代对照、`ε=0.1` 表格型 Q-Learning（3,000 幕） | 自动通过全部课件手算断言；后 100 幕成功率 **94.0%**（随机基线 `6.0%`），贪心回报 **+3** | [脚本](experiments/experiment_5_panda_gridworld.py) · [课堂包](小熊猫走网格课堂演示/README.md) |
| **Bench · 四大算法同预算对照** | Rastrigin 多峰函数（同为 `3,630` 次评价预算）+ 课件版 BP 公式独立复现 | 同预算最优值：**PSO `1.42e-14`** · **GA `5.73e-11`** · **SA `0.995`**（陷入局部极小，与理论预期一致） | [算法目录](algorithms/) · [对照指南](docs/guide/PPT算法实验.md) |

<details>
<summary><strong>🔍 展开查看对原始课件实现缺陷的工程修正与防泄漏细节</strong></summary>

1. **修复未初始化内存与采样密度误读（实验二）**：原始参考代码直接读取未清零的 `np.ndarray` 内存，且误将 `floor(N²/7)×4` 次**有放回**随机赋真当作 `4/7 ≈ 57%` 密度；本实现统一采用零矩阵初始化并从理论上验证有放回密度应为 $1 - e^{-4/7} \approx 43.5\%$，同时提供 `--probability` 独立伯努利抽样开关。
2. **杜绝测试集统计量泄漏与硬编码答案（实验三 / 四）**：BP 网络严格先切分训练/测试集，仅拟合训练集均值与方差；遗传算法单独穷举 $2^{10}=1024$ 种分配方案计算精确全局下界（`96 min`）用于事后审计，绝不将穷举解注入进化种群。
3. **不可变地图配置与标准答案自动断言（实验五）**：通过 `MapConfig` 生成不可变实验变体（修改步长惩罚或迁移陷阱位置），每次运行自动核对课件三次演示与四道练习的精确数值，不一致即返回非零退出码。完整说明见 [实验一至四指南](docs/guide/实验一至四.md) 与 [实验五指南](docs/guide/实验五_小熊猫寻路.md)。

</details>

---

## 🚦 轨二：城市微观交通仿真与“单指标幻觉”（AnyLogic）

在微观交通流仿真中，只盯住 **“已驶出路网车辆的平均行程时间”** 是最常见的方法论陷阱——因为严重拥堵会把大量慢车截留在路网内部（右删失），使它们根本来不及计入“已完成车辆”的分母。

<table>
  <tr>
    <th width="52%">T 型交叉口：5 种子双指标配对斜率图（2,000 s 同一窗口）</th>
    <th width="48%">高架与地面多路口立交：AnyLogic 三维微观车流运行实录</th>
  </tr>
  <tr>
    <td align="center">
      <img src="课设/05_报告修订_20261102/figures/11_replicate_results-annotated.png" width="100%" alt="T 型交叉口五个种子的完成通行车辆数与平均在系统时间配对比较" />
    </td>
    <td align="center">
      <img src="课设/07_第三层次结果_20261103/screenshots/three_d.png" width="100%" alt="AnyLogic 中高架与地面多路口立交三维仿真截图" />
    </td>
  </tr>
  <tr>
    <td><sub>每个随机种子下，<code>5/90</code> 方案的已离开车辆平均耗时均更低（右图），但同一窗口完成的通行辆数全部断崖式下跌（左图） · <a href="课设/05_报告修订_20261102/replicate_runs.csv">原始配对 CSV</a></sub></td>
    <td><sub>融合高架主线、匝道、地面多信号路口、公交停靠与慢行过街的三维微观仿真场景 · <a href="课设/07_第三层次结果_20261103/figures/15_time_distribution-annotated.png">旅程时间分布</a> · <a href="课设/07_第三层次结果_20261103/figures/16_queues-annotated.png">进口排队对比</a></sub></td>
  </tr>
</table>

### 配时对照实证结论（可由 [`recompute_summary.py`](anylogic/development/traffic-lab/recompute_summary.py) 独立核验）

| 仿真场景与实验设计 | 基准配时结果 | 候选配时结果 | 相对变化 | 工程审计结论 |
| :--- | ---: | ---: | ---: | :--- |
| **T 型交叉口 · 已完成车辆平均在系统时间**<br/><sub>5 组相同随机种子配对 · 每次 2,000 s（`30/20` vs `5/90`）</sub> | `102.96 s` | `85.42 s` | **−17.04%** | 表面耗时显著下降，但仅统计了成功驶离路网的车辆（创建至离开全过程耗时） |
| **T 型交叉口 · 同窗口完成通行车辆数**<br/><sub>与上行完全同一批运行记录的双指标联合审计</sub> | `687.6 辆` | `460.4 辆` | **−33.04%** | **吞吐量损失近三分之一**；单看平均时间会产生严重误判，故不评定候选方案总体更优 |
| **高架与地面多路口 · 完整机动车平均旅程时间**<br/><sub>A/C 路口绿信比搜索后候选复跑（`n=2354` vs `n=2431`）</sub> | `353.10 s` | `305.57 s` | **−13.46%** | 主流向旅程时间改善，但部分次要进口排队长度上升，体现多路口时空转移权衡 |

### AnyLogic 原生模型与工程工具清单

| 路网家族 / 工具模块 | 适用探究问题 | 原生 `.alp` / 工具入口 |
| :--- | :--- | :--- |
| **尚宏路—尚苑路配时组** | 同一多进口平面交叉口在固定基准、绿时重分配与长周期下的运行对比 | [155s 固定基准](anylogic/models/shangyuan-155/Shangyuan_155_Public.alp) · [155s 绿时重分配](anylogic/models/shangyuan-155-redistributed/Shangyuan_155_Redistributed_Public.alp) · [200s 长周期](anylogic/models/shangyuan-200/Shangyuan_200_Public.alp) |
| **小寨商圈路网系列** | 复杂多相位商圈路网的可编辑建模、静态基准校验与历史建模反例剖析 | [可编辑推荐版](anylogic/models/xiaozhai-editable/Xiaozhai_Editable.alp) · [课程模型](anylogic/models/xiaozhai-course/Xiaozhai_Course.alp) · [全部版本说明](anylogic/README.md) |
| **T 型路口与高架多路口立交** | 含公交停站、港湾停车、立体匝道与慢行控制的完整三层次课设模型与 R 统计图脚本 | [T-junction.alp](课设/03_AnyLogic模型/T-junction/T-junction.alp) · [flyover.alp](课设/03_AnyLogic模型/flyover/flyover.alp) · [实验台说明](anylogic/development/traffic-lab/README.md) · [课设归档](课设/README.md) |
| **原生建模与几何校验工具** | `.alp` XML 结构规范、车道/停止线/相位门控核验与高架三维空间净空静态审计 | [`anylogic-native-modeling` Skill](anylogic/skills/anylogic-native-modeling/SKILL.md) · [几何审计脚本](anylogic/development/traffic-lab/audit_geometry.py) · [构建记录](anylogic/development/build-and-verification.md) |

> [!NOTE]
> **模型使用与适用边界**：打开任一 `.alp` 前请完整保留所在子目录的相对资源文件；`anylogic/models/` 下的公开精简模型采用占位贴图与合成演示车流，旨在展示原生道路交通库建模结构与校验流程，相关仿真结果仅作教学与方法论研究记录，不作为现实道路现场配时依据。

---

## 🗂️ 仓库全景结构

```text
complex-system-modeling/
├── README.md                         # 项目双轨总览、核心实证结论与快速导航
├── requirements.txt                  # Python 数值实验轻量依赖清单（NumPy / Matplotlib / Pillow）
├── 启动小熊猫寻路.cmd                 # Windows 一键启动小熊猫强化学习桌面互动程序
├── experiments/                      # 轨一核心：5 个课程复杂系统与强化学习实验入口
│   ├── experiment_1_schelling.py     #   01 · Schelling 连续空间居住分离演化
│   ├── experiment_2_voting.py        #   02 · 多数表决与九邻域空间斑图演化
│   ├── experiment_3_bp_network.py    #   03 · BP 神经网络工业质量预测（防泄漏标准化）
│   ├── experiment_4_genetic_algorithm.py # 04 · 遗传算法双机任务均衡分配（含穷举最优校验）
│   ├── experiment_5_panda_gridworld.py   # 05 · 小熊猫 5×5 格子世界、值迭代与 Q-Learning
│   └── panda_gridworld/              #   实验五模块化环境、策略学习、复现断言与 Tkinter GUI
├── algorithms/                       # 轨一基准：BP / GA / PSO / SA 同预算算法实验脚本
├── 小熊猫走网格课堂演示/               # 零第三方依赖的强化学习第一课 Tkinter 交互演示教学包
├── anylogic/                         # 轨二核心：AnyLogic 8.9.9 公开路网模型集与原生建模工具链
│   ├── models/                       #   尚宏路（155s/重分配/200s）、小寨系列与 T 路口原生 .alp
│   ├── development/traffic-lab/      #   T 型与高架案例建模脚本、几何审计与独立统计复算器
│   └── skills/anylogic-native-modeling/ # AnyLogic 原生 .alp 建模规范、已知错误库与校验脚本
├── 课设/                             # 轨二归档：《交通运输综合实验》三层次课设模型、原始数据与 R 绘图源码
├── results/                          # 可由脚本完全再生的演化动图、收敛曲线、Q 表与 JSON 指标
└── docs/                             # 三级文档体系
    ├── guide/                        #   实验一至五及四大算法的参数说明与复现指南
    ├── media/                        #   明暗主题自适应 SVG 视觉资产
    ├── 作业一/ 作业二/ 作业三/         #   历次课程作业报告、封面与历史配图归档
    └── 课程材料/                      #   原始实验讲义与强化学习课件 PDF
```

---

<div align="center">
  <sub>长安大学《复杂系统建模与分析》与《交通运输综合实验》可复现实验工程归档 · 所有图表与统计指标均附原始生成脚本与数据链路</sub>
</div>
