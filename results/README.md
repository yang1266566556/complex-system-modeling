# 运行结果目录

本目录只收录**可由脚本再生**的程序输出；作业报告配图归 [docs/作业一/figures/](../docs/作业一/)。

## 目录索引与再生命令

| 目录 | 产出者 | 再生命令 |
|---|---|---|
| `01_schelling/` | `experiments/experiment_1_schelling.py` | `& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_1_schelling.py' --no-show` |
| `02_voting/` | `experiments/experiment_2_voting.py` | `& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_2_voting.py' --no-show` |
| `03_bp_network/` | `experiments/experiment_3_bp_network.py` | `& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_3_bp_network.py' --no-show` |
| `04_genetic_algorithm/` | `experiments/experiment_4_genetic_algorithm.py` | `& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_4_genetic_algorithm.py' --no-show` |
| `05_panda_gridworld/` | `experiments/experiment_5_panda_gridworld.py` | `& 'D:\anaconda\python.exe' 'D:\complex system modeling\experiments\experiment_5_panda_gridworld.py' --no-show` |
| `ppt_algorithms/BP`、`GA`、`PSO`、`SA` | `algorithms/` 下四个脚本 | `& 'D:\anaconda\python.exe' 'D:\complex system modeling\algorithms\BP_神经网络.py' --no-show`（其余同理） |

## 说明

- 相同参数和随机种子可重复运行；同一输出目录中的同名结果会更新，做参数对照时请指定不同 `--output`。
- 实验五的输出明细（表、图、Q 表）见 [docs/guide/实验五_小熊猫寻路.md](../docs/guide/实验五_小熊猫寻路.md) 第 4 节。
- 历史上的报告配图目录 `monochrome_report/`、`color_keyframes/` 已并入 `docs/作业一/figures/`（内容字节级相同，git 历史可追溯）。
