<picture>
  <source media="(max-width: 650px)" srcset="docs/media/field-record-mobile.png">
  <img src="docs/media/field-record-flyover.png" width="1200" alt="工程实录图版 01。右侧为仓库归档的历史高架多路口 AnyLogic 三维仿真画面，不是现场照片。">
</picture>

# 复杂系统建模与分析

一套路网怎样从文件变成实验？本仓库将**可编辑的原生模型**与**可复算的历史输出**放在一起。封面来自[高架多路口的真实三维运行截图](课设/07_第三层次结果_20261103/screenshots/three_d.png)，不是下面尚宏路—尚苑路的路网，也不是现场航拍。

[查模型结构](#图版-02--从原生文件读出四个路臂)　·　[读配时实验](#图版-03--只看已经出网的车会错过什么)　·　[打开工程](#模型入口)　·　[复算和运行](#复算和运行)

## 图版 02 / 从原生文件读出四个路臂

![从公开 155 秒 ALP 投影四段路臂，按停止线方向读取：北五进五出、南六进五出、东四进二出、西四进三出。](docs/media/field-record-geometry.png)

**这张图只描述 [155 秒公开示例](anylogic/models/shangyuan-155/Shangyuan_155_Public.alp)。** 中心线取自模型道路坐标，线宽不是实际道路宽度。按各臂停止线的名称和所在方向读取进、出口：北 **5/5**，南 **6/5**，东 **4/2**，西 **4/3**。不要把这组数与其他校准版本混用；它也不是现场车道调查。

在 AnyLogic 的 **Main** 中，可以从 `src_north_through`、`to_north_through` 和 `out_north_through` 定位北进口直行的 **CarSource、CarMoveTo、CarDispose**。沿同一条车辆链查看原生模块，再检查其停止线、信号和退出条件，比只看三维动画更容易核对一次运行究竟统计了什么。

## 图版 03 / 只看已经出网的车，会错过什么？

另一个**历史 T 型交叉口**采用五个相同种子、每次 **2,000 秒**，分别比较 30/20 基准与 5/90 候选。这**不是**上图尚宏路公开模型的性能结果。

![T 型交叉口的五种子配对。每行是一组种子，圆为 30/20，方为 5/90。左右两图分别比较已完成车辆平均系统时间与完成辆数，横轴都从零开始。](docs/media/field-record-paired.png)

| 同一窗口的种子均值 | 30/20 基准 | 5/90 候选 | 相对变化 |
| --- | ---: | ---: | ---: |
| 已完成车辆平均系统时间 | 102.96 秒 | 85.42 秒 | −17.04% |
| 完成车辆数 | 687.6 辆 | 460.4 辆 | −33.04% |

**候选的已完成车辆用时缩短，但完成车辆也少了约三分之一。** 系统时间从车辆创建算至离开，不是单独的信号延误；未完成车辆并未进入该平均值。因此这两项数字不足以判定候选总体更好。[五种子原表](课设/05_报告修订_20261102/replicate_runs.csv) · [归档统计](anylogic/development/traffic-lab/verified_summary.json) · [本页图版生成脚本](docs/visual-sources/build_field_record.py)

<details>
<summary><b>对照：封面那个高架案例得到了什么？</b></summary>

高架多路口的另一组历史数据中，基准与候选复跑的已完成机动车平均旅程时间分别为 **353.10 秒**和 **305.57 秒**。部分进口排队反而增加。它并非 T 型实验的额外种子，也不能证明该配时现场可用。[口径、日志与案例索引](anylogic/development/traffic-lab/README.md)

</details>

## 模型入口

| 要查看的问题 | 原生工程或核对材料 |
| --- | --- |
| 同一路口的固定周期、绿时重分配和长周期 | [155 秒固定](anylogic/models/shangyuan-155/Shangyuan_155_Public.alp) · [155 秒重分配](anylogic/models/shangyuan-155-redistributed/Shangyuan_155_Redistributed_Public.alp) · [200 秒周期](anylogic/models/shangyuan-200/Shangyuan_200_Public.alp) |
| 在小寨案例中编辑原生逻辑 | [小寨可编辑版](anylogic/models/xiaozhai-editable/Xiaozhai_Editable.alp) · [模型完整索引](anylogic/README.md) |
| 核对 T 型或高架的历史运行 | [交通实验台](anylogic/development/traffic-lab/README.md) · [历史课设](课设/README.md) |

**打开方法：** 保留整个模型目录的相对资源，再用 **AnyLogic 8.9.9 PLE** 打开 `.alp`。公开精简版使用占位资源和合成车流；它不是原始课设的完整交付。结构检查不等于每台电脑上的 IDE 复测，仿真也不能替代现场安全验收。

## 数值实验 / 从个体决策到群体现象

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="results/01_schelling/schelling.png">
  <img src="results/01_schelling/schelling_evolution.gif" width="700" alt="原仓库 Schelling 数值实验演化动画，展示居民分布变化。这不是交通模型的输出。">
</picture>

[静态结果](results/01_schelling/schelling.png) · [Schelling 实验](experiments/experiment_1_schelling.py) · [表决与退火](experiments/experiment_2_voting.py) · [遗传算法](experiments/experiment_4_genetic_algorithm.py) · [BP 质量预测](experiments/experiment_3_bp_network.py) · [格子世界](docs/guide/实验五_小熊猫寻路.md)

## 复算和运行

复算历史交通结果不需要启动 AnyLogic；在仓库根目录执行：

```bash
python anylogic/development/traffic-lab/recompute_summary.py
```

运行一个小规模 Schelling 实验，使用新目录以免覆盖已有结果：

```bash
python -m pip install numpy matplotlib pillow
python experiments/experiment_1_schelling.py --n 45 --rounds 2 --seed 42 --no-show --output ./runs/schelling-smoke
```

[实验一至四](docs/guide/实验一至四.md) · [BP / GA / PSO / SA 对照](docs/guide/PPT算法实验.md) · [全部结果](results/README.md) · [建模 Skill](https://github.com/yang1266566556/prototypes/tree/main/skills/anylogic-native-modeling)
