"""课堂用格子世界：环境规则。只使用 Python 标准语法，不依赖图形界面。

阅读顺序：reset → get_next_state → calculate_reward → is_terminal → step。
状态使用 (行, 列)，从 0 开始；界面显示时会转成从 1 开始。
本例由人选择动作，尚未包含自动学习算法。
"""

ROWS, COLS = 5, 5
START = (4, 0)
GOAL = (0, 4)
WALLS = {(1, 1), (2, 1), (3, 3)}
TRAPS = {(1, 2), (2, 4), (4, 3)}

STEP_REWARD = -1
GOAL_REWARD = 10
TRAP_REWARD = -10

# 动作空间：动作名称 → 行、列分别改变多少。行号向下增加。
ACTIONS = {
    "up": (-1, 0),
    "down": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}
ACTION_NAMES = {"up": "上", "down": "下", "left": "左", "right": "右"}


class GridWorldEnv:
    """环境：接收动作，产生新状态、奖励和回合结束标志。

    state 是智能体的位置。steps、total_reward 仅用于记录本局表现，
    不参与本例的转移规则；固定地图下，用位置作为状态即可。
    """

    def __init__(self):
        """创建环境并开始第一局。参数：无。"""
        self.reset()

    def reset(self):
        """开始新回合：回到起点，并清空本局统计。

        参数：无。
        返回：初始状态 (行, 列)。
        """
        self.state = START
        self.steps = 0
        self.total_reward = 0
        self.terminated = False
        return self.state

    def get_next_state(self, state, action):
        """状态转移：根据当前位置和动作，计算下一位置。

        参数：
            state: 当前状态 (行, 列)，坐标从 0 开始。
            action: 动作字符串，必须是 up/down/left/right 之一。
        返回：下一状态 (行, 列)。撞墙或越界时，返回原状态。
        注意：只计算结果，不修改环境，也不计算奖励。
        """
        # 先检查动作是否合法。非法字符串属于调用错误，不能让它改变游戏状态。
        if action not in ACTIONS:
            raise ValueError(f"未知动作：{action}；允许的动作：{list(ACTIONS)}")
        row, col = state
        dr, dc = ACTIONS[action]  # 例如 up 对应 (-1, 0)，即行号减 1。
        next_state = (row + dr, col + dc)
        next_row, next_col = next_state
        # 边界判断：行号和列号必须同时落在地图范围内。
        # return 会立即结束函数，因此撞边界时不会继续执行后面的移动。
        if not (0 <= next_row < ROWS and 0 <= next_col < COLS):
            return state
        # 即使没有越界，也可能撞墙；这时动作已尝试，但实际位置不变。
        if next_state in WALLS:
            return state
        # 前两项检查均通过，才允许进入目标格子。
        return next_state

    def calculate_reward(self, next_state):
        """奖励函数：根据这一步到达的位置，计算即时奖励。

        参数：
            next_state: 执行动作后的位置 (行, 列)。
        返回：进入终点 +10，进入陷阱 -10，其他情况 -1。
        注意：终点和陷阱的奖励不再叠加普通步长惩罚。
        """
        # if / elif / else 三个分支互斥，每次只发放一种奖励。
        # 先判断特殊格子，最后处理普通格子，避免在终点多扣一次步长分。
        if next_state == GOAL:
            return GOAL_REWARD
        elif next_state in TRAPS:
            return TRAP_REWARD
        else:
            # 回到起点、普通移动、撞墙和越界，都属于这个分支。
            return STEP_REWARD

    def is_terminal(self, state):
        """判断是否到达终止状态。

        参数：state 是待检查的位置 (行, 列)。
        返回：到达终点或陷阱时为 True，否则为 False。
        """
        # or 表示“满足任意一项即可”：成功到达或失败掉入陷阱都会结束。
        return state == GOAL or state in TRAPS

    def step(self, action):
        """执行一个动作：完成一次“动作 → 新状态 → 奖励”的交互。

        参数：action 是 up/down/left/right 之一，由人或策略选择。
        返回：(next_state, reward, terminated)，分别是新状态、
              本步奖励、回合是否结束。
        异常：回合结束后继续调用会抛出 RuntimeError，需先 reset()。
        本例是便于入门的三返回值接口，不是完整的 Gymnasium 接口。
        """
        # 终止后必须重开，防止反复停在终点并重复获得奖励。
        if self.terminated:
            raise RuntimeError("本局已经结束，请先调用 reset() 开始新局。")

        # 1. 状态转移；2. 计算即时奖励；3. 判断是否终止。
        next_state = self.get_next_state(self.state, action)
        reward = self.calculate_reward(next_state)
        terminated = self.is_terminal(next_state)

        # 4. 更新环境与本局统计。累计奖励是各步奖励的直接相加。
        self.state = next_state
        self.steps += 1  # 每执行一次有效动作调用，步数就加 1，包括撞墙。
        self.total_reward += reward  # 累计奖励更新：旧累计 + 本步即时奖励。
        self.terminated = terminated
        return next_state, reward, terminated
