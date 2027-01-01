# Complex System Modeling · 复杂系统建模与分析

<div align="center">
  <a href="#emergence--spatial-patterns"><img src="docs/media/gallery/01_schelling.gif" width="280" alt="01 Schelling 空间分聚实时演化" /></a>
  <a href="#emergence--spatial-patterns"><img src="docs/media/gallery/02_voting.gif" width="280" alt="02 九邻域表决相变实时演化" /></a>
  <a href="#optimization--neural-benchmarks"><img src="docs/media/gallery/03_pso_swarm.gif" width="280" alt="03 PSO 粒子群 Rastrigin 多峰寻优" /></a>
</div>

<div align="center">
  <a href="#gridworld-reinforcement-learning"><img src="docs/media/gallery/04_panda_rl.gif" width="280" alt="04 小熊猫 5x5 格子世界 Q-Learning 寻路" /></a>
  <a href="#optimization--neural-benchmarks"><img src="docs/media/gallery/05_ga_balance.gif" width="280" alt="05 遗传算法 60 代双机负载均衡" /></a>
  <a href="#micro-traffic-simulation-anylogic"><img src="docs/media/gallery/06_traffic_3d.gif" width="280" alt="06 AnyLogic 高架三维仿真与 T 型路口五种子配对悖论" /></a>
</div>

<h6 align="center">
  <a href="#quick-start">Quick Start</a>
  ·
  <a href="#system-topology">Architecture</a>
  ·
  <a href="#experiments--recipes">Experiments</a>
  ·
  <a href="#micro-traffic-simulation-anylogic">AnyLogic Traffic</a>
  ·
  <a href="#repository-map">Repository Map</a>
  ·
  <a href="docs/README.md">Docs</a>
</h6>

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/AnyLogic-8.9.9_PLE-0F766E?style=flat-square" alt="AnyLogic 8.9.9 PLE" />
  <img src="https://img.shields.io/badge/Interactive_GUI-Tkinter_Zero--Dep-1D4ED8?style=flat-square" alt="Tkinter Zero-Dep GUI" />
  <img src="https://img.shields.io/badge/Reproducibility-Fixed_Seeds_%26_CSV_Audit-D97706?style=flat-square" alt="Reproducible Audit" />
</div>

<br />

上方 6 格画廊全部由仓库内的**真实仿真轨迹与运行日志**生成，点击任意一格即可直达对应实验。本仓库汇集长安大学《复杂系统建模与分析》与《交通运输综合实验》的全部可复现代码与工程——从连续空间里的个体自组织、多峰曲面群体搜索、5×5 格子世界强化学习，一直延伸到 AnyLogic 原生三维微观交通路网与多种子配对审计。

## Quick Start

```bash
# 1. 安装轻量科学计算依赖（NumPy / Matplotlib / Pillow）
python -m pip install -r requirements.txt

# 2. 跑一个 Schelling 涌现实验（输出到独立 runs/ 目录，不覆盖归档结果）
python experiments/experiment_1_schelling.py --n 450 --rounds 30 --seed 42 --no-show --output ./runs/schelling

# 3. 打开零依赖小熊猫强化学习桌面交互界面（Windows 亦可直接双击 启动小熊猫寻路.cmd）
python experiments/experiment_5_panda_gridworld.py --gui-only

# 4. 免启动 AnyLogic IDE，直接用纯 Python 复算交通课设 5 种子配对统计
python anylogic/development/traffic-lab/recompute_summary.py
```

## System Topology

```mermaid
flowchart LR
  subgraph PY["Python 复杂系统与智能算法"]
    E1["01 Schelling 分聚<br/>02 九邻域表决"]
    E2["03 BP 质量预测<br/>04 GA 负载均衡<br/>BP/GA/PSO/SA 基准"]
    E3["05 小熊猫格子世界<br/>Q-Learning + Tkinter GUI"]
  end

  subgraph AL["AnyLogic 8.9.9 微观交通仿真"]
    M1["尚宏路—尚苑路<br/>155s / 重分配 / 200s .alp"]
    M2["小寨多进口路网<br/>可编辑版 / 课程版 .alp"]
    M3["T 型交叉口 & 高架立交<br/>3D 仿真 + 5 种子配对"]
  end

  subgraph AU["可复算产出与工具链"]
    R1["results/<br/>演化 GIF · Q 表 · 指标 JSON"]
    R2["verified_summary.json<br/>recompute_summary.py"]
    R3["anylogic-native-modeling<br/>原生 XML 结构校验 Skill"]
  end

  E1 & E2 & E3 --> R1
  M1 & M2 --> R3
  M3 --> R2
```

## Experiments & Recipes

所有 Python 脚本默认开启 Tkinter 动态演化回放；传入 `--no-show` 可静默导出高清图、CSV 与 JSON，传入 `--seed` 可逐字节复现归档结果。

### Emergence & Spatial Patterns

- **01 · Schelling 居住分离** — [`experiments/experiment_1_schelling.py`](experiments/experiment_1_schelling.py) · [归档输出](results/01_schelling/)
  - 1,000 名居民在连续 `[0,1)²` 平面异步搬迁（邻域半径 `0.1`，温和满意阈值 `0.5`）。
  - 第 31 轮全员满意收敛，平均同类邻居占比从 **49.7% 攀升至 92.5%**——局部温和偏好自发涌现高度宏观隔离。
- **02 · 多数表决与九邻域演化** — [`experiments/experiment_2_voting.py`](experiments/experiment_2_voting.py) · [原始 GIF](results/02_voting/evolution.gif)
  - `300×300` 同步元胞自动机，修复了原课件 `np.ndarray` 未初始化内存问题，并从理论上验证 `floor(N²/7)×4` 有放回抽样密度为 $1 - e^{-4/7} \approx 43.5\%$（而非 57%）；6 步演化后平滑收敛至 **22.6%** 稳定斑图。

```bash
python experiments/experiment_2_voting.py --probability 0.5 --threshold 5 --steps 20 --no-show --output ./runs/voting
```

### Optimization & Neural Benchmarks

- **03 · BP 神经网络工业质量预测** — [`experiments/experiment_3_bp_network.py`](experiments/experiment_3_bp_network.py) · [`metrics.json`](results/03_bp_network/metrics.json)
  - `2–6–1` 结构，严格先做 `320/80` 训练测试切分再仅拟合训练集标准化参数（零数据泄漏），5,000 轮后原量纲测试集 **MAE = 0.560 · RMSE = 0.720 · R² = 0.9866**。
- **04 · 遗传算法双机任务均衡** — [`experiments/experiment_4_genetic_algorithm.py`](experiments/experiment_4_genetic_algorithm.py) · [`summary.json`](results/04_genetic_algorithm/summary.json)
  - 24 种群 × 60 代精英保留搜索，同时独立穷举全部 $2^{10}=1024$ 种分配作事后校验（不注入种群）；将交替分配的 `109 / 83 min` 压至精确全局下界 **96 / 96 min（缩短 11.93%，最优间隙 0）**。
- **Bench · 四大算法同预算横向对照** — [`algorithms/`](algorithms/) · [参数与结果指南](docs/guide/PPT算法实验.md)
  - 在 `Rastrigin` 多峰曲面严格限定同为 **3,630 次**函数评价（支持 `--gif` 直接导出寻优动画）：**PSO `1.42e-14`** · **GA `5.73e-11`** · **SA `0.995`**（单解局部极小，与理论预期一致）。

```bash
python algorithms/PSO_粒子群算法.py --function rastrigin --seed 42 --gif --no-show --output ./runs/pso-gif
```

### GridWorld Reinforcement Learning

- **05 · 小熊猫 5×5 格子世界与 Q-Learning** — [`experiments/experiment_5_panda_gridworld.py`](experiments/experiment_5_panda_gridworld.py) · [独立课堂演示包](小熊猫走网格课堂演示/README.md)
  - 不可变 `MapConfig` 管理地图规则，每次运行自动断言课件三次寻路演示与四道课堂练习答案；接入 `ε=0.1` 表格型 Q-Learning（3,000 幕）后，成功率由随机策略的 **6.0% 跃升至 94.0%**，贪心路线收敛出与值迭代最优解 $Q^*$ 一致的 **8 步 `+3`** 路径。
  - 附带零第三方依赖、Windows DPI 自适应的独立课堂教学包 [`小熊猫走网格课堂演示/`](小熊猫走网格课堂演示/README.md)（[静态对比图](results/05_panda_gridworld/q_策略与价值.png) · [三次寻路对照](results/05_panda_gridworld/demo_三次寻路.png)）。

## Micro-Traffic Simulation (AnyLogic)

在微观交通信号优化中，**“已离开路网车辆的平均耗时变短”不等于“新配时方案更优”**——当严重拥堵把慢车滞留在路网内部时，未驶离的车辆不会进入“已完成车辆”分母，从而制造出虚假的提速幻觉。

| 仿真案例与实验口径 | 基准方案 | 候选方案 | 相对变化 | 审计结论 |
| :--- | ---: | ---: | ---: | :--- |
| **T 型交叉口 · 已完成车辆平均系统时间**（5 种子配对，2,000 s） | `102.96 s` | `85.42 s` | **−17.04%** | 仅统计已完成出网车辆，表面显著提速 |
| **T 型交叉口 · 同窗口完成通行辆数**（同批运行双指标联合核对） | `687.6 辆` | `460.4 辆` | **−33.04%** | **吞吐量损失近三分之一**，不能评定候选更优 |
| **高架与地面多路口 · 完整机动车旅程时间**（A/C 绿信比复跑） | `353.10 s` | `305.57 s` | **−13.46%** | 主流向提速伴随部分次要进口排队增长 |

<details>
<summary><strong>展开查看高清配对原图、高架三维实拍与全部原生 <code>.alp</code> 入口</strong></summary>

<br />

<p align="center">
  <a href="课设/05_报告修订_20261102/figures/11_replicate_results-annotated.png"><img src="课设/05_报告修订_20261102/figures/11_replicate_results-annotated.png" width="49%" alt="T 型交叉口五种子配对双指标对比原图" /></a>
  <a href="课设/07_第三层次结果_20261103/screenshots/three_d.png"><img src="课设/07_第三层次结果_20261103/screenshots/three_d.png" width="49%" alt="高架与地面多路口 AnyLogic 三维仿真原图" /></a>
</p>

- **尚宏路—尚苑路配时组**：[155s 固定基准](anylogic/models/shangyuan-155/Shangyuan_155_Public.alp) · [155s 绿时重分配](anylogic/models/shangyuan-155-redistributed/Shangyuan_155_Redistributed_Public.alp) · [200s 长周期](anylogic/models/shangyuan-200/Shangyuan_200_Public.alp)
- **小寨商圈多进口路网**：[可编辑推荐版](anylogic/models/xiaozhai-editable/Xiaozhai_Editable.alp) · [课程模型](anylogic/models/xiaozhai-course/Xiaozhai_Course.alp) · [完整版本与反例索引](anylogic/README.md)
- **历史课设与复算工具**：[T-junction.alp](课设/03_AnyLogic模型/T-junction/T-junction.alp) · [flyover.alp](课设/03_AnyLogic模型/flyover/flyover.alp) · [原始配对 CSV](课设/05_报告修订_20261102/replicate_runs.csv) · [`verified_summary.json`](anylogic/development/traffic-lab/verified_summary.json) · [几何静态审计](anylogic/development/traffic-lab/audit_geometry.py)
- **原生建模 Skill**：[`anylogic-native-modeling`](anylogic/skills/anylogic-native-modeling/SKILL.md)（含 `.alp` 结构规范、已知报错库与自动化检查脚本）

</details>

> [!NOTE]
> 打开任意 `.alp` 请完整保留所在子目录的相对资源，并使用 **AnyLogic 8.9.9 PLE** 运行。`anylogic/models/` 下的公开精简模型采用占位贴图与合成演示车流，全部仿真结果仅作教学与方法论审计记录，不作为现实道路配时部署依据。

## Repository Map

| 路径 | 职责与内容 | 推荐入口 |
| :--- | :--- | :--- |
| [`experiments/`](experiments/) | 课程 5 个核心实验入口及 `panda_gridworld/` 模块化包 | [`experiment_1_schelling.py`](experiments/experiment_1_schelling.py) … [`experiment_5_panda_gridworld.py`](experiments/experiment_5_panda_gridworld.py) |
| [`algorithms/`](algorithms/) | BP / GA / PSO / SA 同预算算法实验脚本（支持 `--gif`） | [算法对照指南](docs/guide/PPT算法实验.md) |
| [`小熊猫走网格课堂演示/`](小熊猫走网格课堂演示/) | 零第三方依赖 Tkinter 强化学习第一课互动教学包 | [课堂说明](小熊猫走网格课堂演示/README.md) · [`启动小熊猫寻路.cmd`](启动小熊猫寻路.cmd) |
| [`anylogic/`](anylogic/) | 公开 `.alp` 路网集、交通实验台脚本与原生建模校验 Skill | [`anylogic/README.md`](anylogic/README.md) · [`traffic-lab`](anylogic/development/traffic-lab/README.md) |
| [`课设/`](课设/) | 《交通运输综合实验》三层次课设模型、原始数据与 R 绘图脚本 | [`课设/README.md`](课设/README.md) |
| [`results/`](results/) | 可由脚本完全再生的图版、动态 GIF、Q 表与 JSON 指标 | [`results/README.md`](results/README.md) |
| [`docs/`](docs/) | 实验指南 `guide/`、历次作业报告、原始课件 PDF 与画廊动图 | [`docs/README.md`](docs/README.md) · [实验一至四](docs/guide/实验一至四.md) · [实验五](docs/guide/实验五_小熊猫寻路.md) |
