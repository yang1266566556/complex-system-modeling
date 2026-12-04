# 脚本测试记录

> Inherited handoff evidence, not an independent C0 pass. Read [C0 tool boundaries](codex-tool-boundaries.md) first. Treat uncorroborated historical claims as hypotheses and verify them on the target IDE before use.

所有测试都在真实文件上执行，命令与输出原样保留。被测模型：`xiaozhai_v10.alp`
（AnyLogic 8.9 PLE，8 路 / 12 连接 / 4 停止线 / 4 相位 / 24 个流程块）。

## 正向测试（应无发现）

| 脚本 | 命令 | 结果 | 判定 |
|---|---|---|---|
| `inspect_model.py` | `python scripts/inspect_model.py xiaozhai_v10.alp` | 输出 8 路、4 停止线、12 连接、4 相位、8×3 块、7 个变量、1 个实验 | 通过 |
| `validate_references.py` | `python scripts/validate_references.py xiaozhai_v10.alp` | `no findings`，退出码 0 | 通过 |
| `check_portability.py` | `python scripts/check_portability.py xiaozhai_v10.alp` | `no findings`，3 条提示（库图标、model.properties），退出码 0 | 通过 |
| `diff_model.py` | `python scripts/diff_model.py v9.alp v10.alp` | +20 对象（8 路 + 12 连接）、−16 旧连接，退出码 1（有差异） | 通过 |

## 负面测试（应检出故障）

在 `/tmp/negtest/` 中复制 v10 并注入故障，不触碰原始文件。

### validate_references.py — 注入 3 处故障

| 注入的故障 | 检出结果 |
|---|---|
| `src_north_through.laneIndex = 5`（超出 1 条正向车道） | ✅ `laneIndex 5 outside forward lanes of app_north (1)` |
| 一条 `LaneConnector` 的 `TargetId` 改为 `9999999999999` | ✅ `TargetId 9999999999999 does not match any road` |
| `sl_north.LeftLane = 3`（超出车道数） | ✅ `LeftLane 3 exceeds lane count 1 of app_north` |

3/3 全部检出，退出码 1。

### check_portability.py — 注入资源缺失

把 `3d/car.dae` 的资源路径改为 `assets/missing.dae`：

✅ 检出 `project asset missing on disk: assets/missing.dae`，退出码 1。
（同时正确地把两个 AnyLogic 库图标降级为提示，未误报为故障。）

### inspect_model.py — 非 XML 输入

输入一个内容为 `this is not xml` 的文件：

✅ 输出 `cannot parse notxml.alp: syntax error: line 1, column 0`，退出码 2。

## 已知误报（已修正，记录以免复发）

| 早期误报 | 原因 | 修正 |
|---|---|---|
| `s://www.anylogic.com` 被判为绝对路径 | 正则把 `https://` 里的 `s:/` 当成盘符 | 加负向断言 `(?<![A-Za-z:])` |
| `diag_A.txt`、`result_A.txt` 被判为缺失资源 | 扫描了代码字符串里的任意文件名 | 只检查结构化字段（Resource / ImageResourceReference） |
| 两个 AnyLogic 库图标被判为缺失资源 | 未区分库图标与项目资源 | 无目录分隔符的文件名降级为提示 |

## 未覆盖

- 没有对"结构损坏导致打不开"的负面测试（例如元素顺序错乱）。原因：这类故障
  只有 IDE 能判定，脚本无法区分"可解析"与"可打开"。该场景由 P0.5 的 GUI 验证覆盖。
- 未测试 `.alpx`（zip 容器），当前项目只用 `.alp`。

## 真实失败反例（2026-12-02）

`xiaozhai_v10.alp`：`inspect_model.py` 与旧版 `validate_references.py` 均通过，
但 IDE 打开时报 `Index -1 out of bounds for length 0`，堆栈落在
`Road.setPointList`。

据此新增点数规则后复测：

| 文件 | 道路/连接点数 | 新规则结果 |
|---|---|---|
| `xiaozhai_v10.alp` | 2 / 2 | 20 条发现（8 路 + 12 连接），退出码 1 |
| `xiaozhai_v9.alp` | 6 / 9 | `no findings`，退出码 0 |

**这条规则的价值**：它把一次真实的 IDE 失败变成了静态可检的规则。
但它仍然只能证明"点列表格式合法"，不能证明"文件能打开"——两者不是一回事。
