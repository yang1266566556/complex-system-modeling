"""格子世界课堂界面。运行：python gridworld_demo.py。

阅读核心原理时先看 gridworld_env.py；本文件只处理显示和鼠标输入。
界面使用标准库 Tkinter，熊猫 PNG 已附带，不需要安装图像处理包。
"""

import ctypes
import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk

from gridworld_env import (
    ACTIONS, ACTION_NAMES, COLS, GOAL, GOAL_REWARD, ROWS, START,
    STEP_REWARD, TRAPS, TRAP_REWARD, WALLS, GridWorldEnv,
)

# 以下尺寸是 100% 显示缩放时的参考值；绘制前统一经 px() 换算。
CELL, MARGIN = 84, 30
BG, WHITE, INK = "#F2F5F8", "#FFFFFF", "#203047"
MUTED, ACCENT = "#596B81", "#247C76"
FONT = "Microsoft YaHei UI"


def enable_high_dpi():
    """在创建窗口前启用 Windows 高清显示。参数：无。

    只设置当前程序的 DPI 感知，不更改系统显示设置。
    非 Windows 平台直接跳过；较旧 Windows 使用兼容接口。
    """
    if sys.platform != "win32":  # macOS / Linux 没有这些 Windows 接口。
        return
    try:
        # -4 表示 Per-Monitor V2；避免 Windows 把低分辨率窗口整体拉伸。
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except (AttributeError, OSError):
        # 老系统没有新接口时仍可使用系统级 DPI 感知。
        ctypes.windll.user32.SetProcessDPIAware()


def position_text(state):
    """转换为课堂使用的坐标文字。

    参数：state 是从 0 开始的 (行, 列)。
    返回：从 1 开始的字符串，例如 (4, 0) → '(5, 1)'。
    """
    row, col = state
    return f"({row + 1}, {col + 1})"


class GridWorldApp:
    """将学生的输入转换为动作，并显示环境返回的状态和奖励。"""

    def __init__(self, root):
        """建立环境、加载形象并创建界面。

        参数：root 是已创建的 tkinter.Tk 主窗口。
        """
        self.root = root
        self.env = GridWorldEnv()
        self.scale = max(1.0, root.winfo_fpixels("1i") / 96)
        self.cell, self.margin = self.px(CELL), self.px(MARGIN)
        self.buttons = {}
        self.score_text = tk.StringVar()
        self.state_text = tk.StringVar()
        self.feedback_text = tk.StringVar()
        self.message_text = tk.StringVar()
        # 使用最接近当前 DPI 的预制图片，避免放大小图片造成模糊。
        size = min(range(64, 257, 16), key=lambda n: abs(n - self.px(64)))
        image_path = Path(__file__).with_name("assets") / f"panda_{size}.png"
        self.avatar = tk.PhotoImage(master=root, file=str(image_path))
        self.configure_style()
        self.build_ui()
        self.reset_game()

    def px(self, value):
        """把设计尺寸换算成当前屏幕像素。

        参数：value 是 100% 缩放时的尺寸。返回：缩放后的整数像素。
        """
        return round(value * self.scale)

    def configure_style(self):
        """统一高清字体、按钮和表格样式。参数：无。"""
        u = self.px
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=WHITE)
        # 每轮设置一种文字样式，依次读取名称、字号、前景、背景和字重。
        # Tk 字号取负数表示像素，避免与系统 DPI 再重复缩放。
        for name, size, color, background, weight in [
            ("TLabel", 14, INK, BG, "normal"),
            ("Title.TLabel", 27, INK, BG, "bold"),
            ("Subtitle.TLabel", 13, MUTED, BG, "normal"),
            ("Card.TLabel", 14, INK, WHITE, "normal"),
            ("Caption.TLabel", 12, MUTED, WHITE, "normal"),
            ("Section.TLabel", 15, INK, WHITE, "bold"),
            ("Score.TLabel", 44, ACCENT, WHITE, "bold"),
        ]:
            style.configure(name, font=(FONT, -u(size), weight),
                            foreground=color, background=background)
        style.configure("TButton", font=(FONT, -u(14)), padding=(u(15), u(9)),
                        background="#EDF4F4", foreground=ACCENT,
                        borderwidth=0, focuscolor="#EDF4F4", relief="flat")
        style.map("TButton", background=[("disabled", "#F2F4F6"),
                  ("pressed", "#C4E3DD"), ("active", "#DDEEEA")],
                  foreground=[("disabled", "#93A1B2")])
        style.configure("Treeview", font=(FONT, -u(12)), rowheight=u(31),
                        background=WHITE, fieldbackground=WHITE, foreground=INK,
                        borderwidth=0, relief="flat")
        style.configure("Treeview.Heading", font=(FONT, -u(12), "bold"),
                        background="#EFF4F8", foreground=MUTED,
                        padding=(u(4), u(7)), relief="flat")
        style.map("Treeview", background=[("selected", "#DDEEEA")],
                  foreground=[("selected", INK)])
        style.configure("Vertical.TScrollbar", arrowsize=u(12))

    def build_ui(self):
        """布置地图和右侧操作区，绑定鼠标与键盘。参数：无。"""
        u = self.px
        self.root.title("强化学习课堂 · 小熊猫寻路")
        self.root.configure(bg=BG)
        width, height = u(1100), u(700)
        x = max(0, (self.root.winfo_screenwidth() - width) // 2)
        y = max(0, (self.root.winfo_screenheight() - height) // 2 - u(20))
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(u(1060), u(700))
        page = ttk.Frame(self.root, padding=u(24))
        page.pack(fill="both", expand=True)
        ttk.Label(page, text="小熊猫的寻路冒险", style="Title.TLabel").pack(anchor="w")
        ttk.Label(page, text="强化学习课堂  /  选择动作，观察反馈，再决定下一步。",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(u(5), u(22)))
        body = ttk.Frame(page)
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body, style="Card.TFrame", padding=u(16))
        left.pack(side="left", anchor="n", padx=(0, u(20)))
        ttk.Label(left, text="探索地图", style="Section.TLabel").pack(anchor="w", pady=(0, u(9)))
        self.canvas = tk.Canvas(left, width=self.margin + COLS * self.cell + u(4),
                                height=self.margin + ROWS * self.cell + u(4),
                                bg=WHITE, highlightthickness=0, cursor="hand2")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_board_click)
        ttk.Label(left, text="点击小熊猫相邻的一格，也可使用右侧方向按钮。",
                  style="Caption.TLabel").pack(anchor="w", pady=(u(10), u(8)))
        rules = (f"普通一步 {STEP_REWARD:+d}    到达终点 {GOAL_REWARD:+d}    掉入陷阱 {TRAP_REWARD:+d}\n"
                 "撞墙留在原地并扣分；进入终点或陷阱只计对应奖励。")
        ttk.Label(left, text=rules, style="Caption.TLabel").pack(anchor="w")
        right = ttk.Frame(body, style="Card.TFrame", padding=u(20))
        right.pack(side="left", fill="both", expand=True)
        ttk.Label(right, text="本局累计奖励", style="Section.TLabel").pack(anchor="w")
        ttk.Label(right, textvariable=self.score_text, style="Score.TLabel").pack(anchor="w", pady=(u(3), 0))
        ttk.Label(right, textvariable=self.state_text, style="Card.TLabel").pack(anchor="w", pady=(0, u(15)))
        ttk.Separator(right).pack(fill="x", pady=(0, u(13)))
        ttk.Label(right, text="这一步发生了什么？", style="Section.TLabel").pack(anchor="w", pady=(0, u(7)))
        ttk.Label(right, textvariable=self.feedback_text, style="Card.TLabel",
                  wraplength=u(450)).pack(anchor="w")
        ttk.Label(right, textvariable=self.message_text, style="Caption.TLabel",
                  wraplength=u(450)).pack(anchor="w", pady=(u(6), u(12)))
        self.build_controls(right)
        self.build_history(right)

    def build_controls(self, parent):
        """创建方向按钮及重开按钮。

        参数：parent 是放置按钮的父容器。
        """
        u = self.px
        controls = ttk.Frame(parent, style="Card.TFrame")
        controls.pack(anchor="w", pady=(0, u(18)))
        # 一行数据对应一个方向按钮；循环让四个按钮使用同一套创建逻辑。
        for action, row, col, text in [
            ("up", 0, 1, "↑ 上"), ("left", 1, 0, "← 左"),
            ("down", 1, 1, "↓ 下"), ("right", 1, 2, "右 →"),
        ]:
            # a=action 把本轮动作固定下来，否则回调可能都使用最后一个动作。
            button = ttk.Button(controls, text=text, width=5,
                                command=lambda a=action: self.move(a))
            button.grid(row=row, column=col, padx=u(3), pady=u(3))
            self.buttons[action] = button
        ttk.Button(controls, text="重新开始", command=self.reset_game).grid(
            row=0, column=3, rowspan=2, padx=(u(12), 0))
        # 键盘和鼠标最终都调用 move()，因此动作规则不会出现两套实现。
        for key, action in [("Up", "up"), ("Down", "down"), ("Left", "left"), ("Right", "right")]:
            self.root.bind(f"<{key}>", lambda event, a=action: self.on_arrow_key(event, a))

    def build_history(self, parent):
        """创建逐步交互记录表。

        参数：parent 是放置记录表的父容器。
        """
        u = self.px
        ttk.Label(parent, text="交互记录", style="Section.TLabel").pack(anchor="w", pady=(0, u(8)))
        table = ttk.Frame(parent, style="Card.TFrame")
        table.pack(fill="x")
        columns = ("step", "state", "action", "next", "reward", "total")
        self.history = ttk.Treeview(table, columns=columns, show="headings", height=5)
        # zip 将列名、表头和宽度配对；每轮设置一列，顺序和交互数据一致。
        for name, heading, width in zip(columns,
                ("步", "原状态", "动作", "新状态", "奖励", "累计"),
                (32, 76, 45, 76, 50, 50)):
            self.history.heading(name, text=heading)
            self.history.column(name, width=u(width), minwidth=u(width), anchor="center")
        self.history.tag_configure("alternate", background="#F5F8FB")
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.history.yview)
        self.history.configure(yscrollcommand=scrollbar.set)
        self.history.pack(side="left", fill="x", expand=True)
        scrollbar.pack(side="right", fill="y")

    def rounded_rectangle(self, x, y, width, height, fill, outline=""):
        """在画布上画圆角格子或墙砖。

        参数：x/y 是左上角像素坐标；width/height 是像素宽高；
              fill 是填充色；outline 是边框色，空字符串表示无边框。
        """
        r = self.px(8)
        points = [x+r, y, x+width-r, y, x+width, y, x+width, y+r,
                  x+width, y+height-r, x+width, y+height, x+width-r, y+height,
                  x+r, y+height, x, y+height, x, y+height-r, x, y+r, x, y]
        self.canvas.create_polygon(points, smooth=True, splinesteps=20,
                                   fill=fill, outline=outline, width=self.px(1))

    def draw_board(self):
        """按环境当前状态重画地图。参数：无。绘图不改变环境状态。"""
        u, c = self.px, self.canvas
        c.delete("all")
        # 两个循环分别画行编号和列编号，显示用编号比内部坐标大 1。
        for row in range(ROWS):
            c.create_text(self.margin / 2, self.margin + (row + .5) * self.cell,
                          text=str(row + 1), fill=MUTED, font=(FONT, -u(12)))
        for col in range(COLS):
            c.create_text(self.margin + (col + .5) * self.cell, self.margin / 2,
                          text=str(col + 1), fill=MUTED, font=(FONT, -u(12)))
        # 外层遍历行，内层遍历列；总计绘制 ROWS × COLS 个格子。
        for row in range(ROWS):
            for col in range(COLS):
                state = (row, col)
                x, y = self.margin + col * self.cell, self.margin + row * self.cell
                fill, label, color = "#F4F7FB", "", MUTED
                # 根据格子类型选择外观；这里只控制绘制，奖励仍由环境决定。
                if state == START:
                    fill, label, color = "#E7F1FC", "起点", "#426D9E"
                elif state == GOAL:
                    fill, label, color = "#E1F2E9", "终点", "#247752"
                elif state in TRAPS:
                    fill, label, color = "#FCECEE", "陷阱", "#A54456"
                elif state in WALLS:
                    fill, label = "#E5EBF2", "墙"
                self.rounded_rectangle(x+u(3), y+u(3), self.cell-u(6), self.cell-u(6), fill)
                # 普通格子留白；特殊格子再叠加旗帜、洞口或砖墙图形。
                if state == GOAL:
                    c.create_line(x+u(32), y+u(16), x+u(32), y+u(51), fill=ACCENT, width=u(3))
                    c.create_polygon(x+u(33), y+u(16), x+u(62), y+u(23),
                                     x+u(52), y+u(37), x+u(33), y+u(31), fill="#3E9E79", outline="")
                elif state in TRAPS:
                    c.create_oval(x+u(18), y+u(23), x+u(66), y+u(51), fill="#C77583", outline="")
                    c.create_oval(x+u(23), y+u(27), x+u(61), y+u(46), fill="#884350", outline="")
                elif state in WALLS:
                    # 同一种墙砖按三个位置重复绘制，不影响墙的碰撞逻辑。
                    for dx, dy, width in [(18, 19, 48), (18, 35, 22), (44, 35, 22)]:
                        self.rounded_rectangle(x+u(dx), y+u(dy), u(width), u(12), "#ADBBCB")
                if label:  # 没有标签的普通格子不需要绘制文字。
                    c.create_text(x+self.cell/2, y+self.cell-u(14), text=label,
                                  fill=color, font=(FONT, -u(12)))
        # 最后画角色，保证它位于背景之上；保留底部标签可辨认终点/陷阱。
        self.draw_agent(self.env.state)

    def draw_agent(self, state):
        """在指定格子画熊猫形象。

        参数：state 是内部 (行, 列)。图片已按当前 DPI 选好，直接原尺寸显示。
        """
        row, col = state
        x = self.margin + (col + .5) * self.cell
        y = self.margin + row * self.cell + self.px(36)
        self.canvas.create_image(x, y, image=self.avatar)

    def refresh(self):
        """同步位置、步数、分数和方向按钮状态。参数：无。"""
        self.score_text.set(f"{self.env.total_reward:+d}")
        self.state_text.set(f"当前位置 {position_text(self.env.state)}     ·     已走 {self.env.steps} 步")
        # 回合结束则禁用四个方向按钮；重开后恢复，防止重复计分。
        for button in self.buttons.values():
            if self.env.terminated:
                button.configure(state="disabled")
            else:
                button.configure(state="normal")
        self.draw_board()

    def move(self, action):
        """将人的动作交给环境，并显示这次交互结果。

        参数：action 是 up/down/left/right 之一。
        核心调用：next_state, reward, terminated = env.step(action)。
        """
        # 按键或点击可能仍传入；终止后直接返回，不再让环境执行动作。
        if self.env.terminated:
            return
        old_state = self.env.state
        next_state, reward, terminated = self.env.step(action)
        self.feedback_text.set(f"{position_text(old_state)}  → {ACTION_NAMES[action]} →  "
                               f"{position_text(next_state)}    本步 {reward:+d}")
        # 按“已结束 / 被挡住 / 正常移动”三个互斥情况给出文字反馈。
        if terminated:
            if next_state == GOAL:
                message = "到达终点，本局成功！"
            else:
                message = "掉入陷阱，本局结束。"
            self.message_text.set(message + " 点击“重新开始”再试一局。")
        elif old_state == next_state:
            self.message_text.set(f"撞到墙或边界：位置不变，本步奖励 {STEP_REWARD:+d}。")
        else:
            self.message_text.set("当前位置发生了变化。下一步准备怎么走？")
        # 每次动作增加一行。奇数行使用浅底色，便于课堂逐行对照。
        tags = ("alternate",) if self.env.steps % 2 else ()
        item = self.history.insert("", "end", tags=tags, values=(self.env.steps,
            position_text(old_state), ACTION_NAMES[action], position_text(next_state),
            f"{reward:+d}", f"{self.env.total_reward:+d}"))
        self.history.see(item)
        self.refresh()

    def on_board_click(self, event):
        """将相邻格子的鼠标点击转换为方向动作。

        参数：event 是鼠标事件，event.x/y 是画布内的像素坐标。
        非相邻格子的点击只给提示，不产生环境交互，也不扣分。
        """
        if self.env.terminated:  # 结束的回合不再接收新动作。
            return
        # 去掉编号区，再整除每格宽度，就得到点击的行列号。
        row = (event.y - self.margin) // self.cell
        col = (event.x - self.margin) // self.cell
        if not (0 <= row < ROWS and 0 <= col < COLS):  # 点击地图外不做处理。
            return
        delta = (row - self.env.state[0], col - self.env.state[1])
        # 遍历四个方向，寻找与点击位移一致的动作。
        for action, direction in ACTIONS.items():
            if delta == direction:
                self.move(action)
                return  # 找到就立即执行并结束，无需再检查剩下的方向。
        # 完整遍历仍未找到：点了自身、斜格或远处格子，禁止“瞬移”。
        self.message_text.set("请选择上下左右相邻的一格，或使用方向按钮。")

    def on_arrow_key(self, event, action):
        """处理可选的方向键输入。

        参数：event 是 Tkinter 键盘事件；action 是对应方向字符串。
        返回：'break'，阻止其他控件重复处理这次按键。
        """
        self.move(action)
        return "break"

    def reset_game(self):
        """重开一局，清空统计与交互记录。参数：无。"""
        self.env.reset()
        self.history.delete(*self.history.get_children())
        self.feedback_text.set("尚未行动。小熊猫正在起点等你。")
        self.message_text.set("目标：避开陷阱，到达右上角的旗帜。")
        self.refresh()


def main():
    """先启用高清显示，再创建窗口并等待输入事件。参数：无。"""
    enable_high_dpi()  # 必须在 tk.Tk() 之前调用，否则窗口可能已被系统缩放。
    root = tk.Tk()
    GridWorldApp(root)
    root.mainloop()


if __name__ == "__main__":  # 直接运行时启动；被练习代码 import 时不弹出窗口。
    main()
