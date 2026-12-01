"""可点击的课堂界面。效果与课堂演示一致：点相邻格、方向按钮、方向键，都走同一套环境规则。

相对课堂界面，这里多了三样对写复现报告有用的东西：
1. 同时显示界面坐标和代码坐标，并写出「候选格子」和实际停下的格子。
2. 一键重放课件三次演示和课堂练习的动作序列，交互记录可以对照课件。
3. 可选：随机走一局，或先按课件公式训练 Q 学习，再按贪心策略走一局。
   训练是扩展功能。课堂原程序的动作由人来选，本身不会学习。
"""

from __future__ import annotations

import ctypes
import sys
from pathlib import Path

import tkinter as tk
from tkinter import ttk

from .coords import ACTION_NAMES, ACTIONS, fmt_code, fmt_ui
from .env import COURSE, GridWorldEnv, MapConfig
from .reproduce import KIND_CN, actions_from_cn

CELL, MARGIN = 84, 30
BG, WHITE, INK = "#F2F5F8", "#FFFFFF", "#203047"
MUTED, ACCENT = "#596B81", "#247C76"
FONT = "Microsoft YaHei UI"

PRESETS = [
    ("演示1 向下越界", "下"),
    ("演示2 向右三次", "右,右,右"),
    ("演示3 上四右四", "上,上,上,上,右,右,右,右"),
    ("练习 上右右上", "上,右,右,上"),
]


def enable_high_dpi() -> None:
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except (AttributeError, OSError):
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except (AttributeError, OSError):
            pass


def find_panda_image(scale_px: int) -> Path:
    """优先用本实验自带的熊猫图；没有就回退到课堂演示文件夹里的原图。"""
    here = Path(__file__).resolve().parent
    roots = [
        here / "assets",
        here.parent / "assets",
        Path(r"D:\yangz\大三上\复杂系统建模\小熊猫走网格课堂演示") / "assets",
    ]
    size = min(range(64, 257, 16), key=lambda n: abs(n - scale_px))
    for root in roots:
        path = root / f"panda_{size}.png"
        if path.is_file():
            return path
    raise FileNotFoundError(
        "找不到 panda_*.png。请把课堂演示的 assets 文件夹复制到本实验的 assets 目录。"
    )


class GridWorldApp:
    def __init__(self, root: tk.Tk, config: MapConfig | None = None):
        self.root = root
        self.config = config or COURSE
        self.env = GridWorldEnv(self.config)
        self.q_table = None
        self.playing = False
        self.scale = max(1.0, root.winfo_fpixels("1i") / 96.0)
        self.cell = self.px(CELL)
        self.margin = self.px(MARGIN)
        self.buttons: dict[str, ttk.Button] = {}
        self.score_text = tk.StringVar()
        self.state_text = tk.StringVar()
        self.feedback_text = tk.StringVar()
        self.message_text = tk.StringVar()
        self.show_q = tk.BooleanVar(value=False)
        image_path = find_panda_image(self.px(64))
        self.avatar = tk.PhotoImage(master=root, file=str(image_path))
        self._configure_style()
        self._build_ui()
        self.reset_game()

    def px(self, value: float) -> int:
        return round(value * self.scale)

    def _configure_style(self) -> None:
        u = self.px
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=WHITE)
        for name, size, color, background, weight in [
            ("TLabel", 13, INK, BG, "normal"),
            ("Title.TLabel", 24, INK, BG, "bold"),
            ("Subtitle.TLabel", 12, MUTED, BG, "normal"),
            ("Card.TLabel", 13, INK, WHITE, "normal"),
            ("Caption.TLabel", 11, MUTED, WHITE, "normal"),
            ("Section.TLabel", 14, INK, WHITE, "bold"),
            ("Score.TLabel", 40, ACCENT, WHITE, "bold"),
        ]:
            style.configure(name, font=(FONT, -u(size), weight),
                            foreground=color, background=background)
        style.configure("TButton", font=(FONT, -u(12)), padding=(u(10), u(7)),
                        background="#EDF4F4", foreground=ACCENT, borderwidth=0)
        style.map("TButton",
                  background=[("disabled", "#F2F4F6"), ("pressed", "#C4E3DD"), ("active", "#DDEEEA")],
                  foreground=[("disabled", "#93A1B2")])
        style.configure("Treeview", font=(FONT, -u(11)), rowheight=u(28),
                        background=WHITE, fieldbackground=WHITE, foreground=INK)
        style.configure("Treeview.Heading", font=(FONT, -u(11), "bold"),
                        background="#EFF4F8", foreground=MUTED)
        style.configure("TCheckbutton", background=WHITE, font=(FONT, -u(12)))

    def _build_ui(self) -> None:
        u = self.px
        cfg = self.config
        self.root.title("复现实验 · 小熊猫寻路")
        self.root.configure(bg=BG)
        width, height = u(1180), u(760)
        x = max(0, (self.root.winfo_screenwidth() - width) // 2)
        y = max(0, (self.root.winfo_screenheight() - height) // 2 - u(20))
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        page = ttk.Frame(self.root, padding=u(20))
        page.pack(fill="both", expand=True)
        ttk.Label(page, text="小熊猫寻路", style="Title.TLabel").pack(anchor="w")
        ttk.Label(page, text="课件规则不变。点相邻一格、方向按钮或方向键，都会调用同一个 env.step()。",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(u(4), u(16)))

        body = ttk.Frame(page)
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body, style="Card.TFrame", padding=u(14))
        left.pack(side="left", anchor="n", padx=(0, u(16)))
        ttk.Label(left, text="地图（编号是课件界面坐标）", style="Section.TLabel").pack(anchor="w", pady=(0, u(8)))
        self.canvas = tk.Canvas(
            left,
            width=self.margin + cfg.cols * self.cell + u(4),
            height=self.margin + cfg.rows * self.cell + u(4),
            bg=WHITE, highlightthickness=0, cursor="hand2",
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_board_click)
        ttk.Label(left, text="点击小熊猫上下左右相邻的一格。点远处的格子不会移动，也不扣分。",
                  style="Caption.TLabel").pack(anchor="w", pady=(u(8), u(6)))
        rules = (f"普通一步 / 撞墙 / 越界  {cfg.step_reward:+d}     "
                 f"终点  {cfg.goal_reward:+d}     陷阱  {cfg.trap_reward:+d}\n"
                 "终点和陷阱不再叠加普通步的扣分。撞墙或越界留在原地，仍计一步。")
        ttk.Label(left, text=rules, style="Caption.TLabel").pack(anchor="w")

        right = ttk.Frame(body, style="Card.TFrame", padding=u(16))
        right.pack(side="left", fill="both", expand=True)
        ttk.Label(right, text="本局累计回报 G₀", style="Section.TLabel").pack(anchor="w")
        ttk.Label(right, textvariable=self.score_text, style="Score.TLabel").pack(anchor="w")
        ttk.Label(right, textvariable=self.state_text, style="Card.TLabel").pack(anchor="w", pady=(0, u(10)))

        ttk.Label(right, text="这一步发生了什么", style="Section.TLabel").pack(anchor="w", pady=(0, u(6)))
        ttk.Label(right, textvariable=self.feedback_text, style="Card.TLabel", wraplength=u(520)).pack(anchor="w")
        ttk.Label(right, textvariable=self.message_text, style="Caption.TLabel",
                  wraplength=u(520)).pack(anchor="w", pady=(u(4), u(10)))

        self._build_controls(right)
        self._build_presets(right)
        self._build_learn(right)
        self._build_history(right)

    def _build_controls(self, parent: ttk.Frame) -> None:
        u = self.px
        box = ttk.Frame(parent, style="Card.TFrame")
        box.pack(anchor="w", pady=(0, u(10)))
        for action, row, col, text in [
            ("up", 0, 1, "↑ 上"), ("left", 1, 0, "← 左"),
            ("down", 1, 1, "↓ 下"), ("right", 1, 2, "右 →"),
        ]:
            btn = ttk.Button(box, text=text, width=6, command=lambda a=action: self.move(a))
            btn.grid(row=row, column=col, padx=u(3), pady=u(3))
            self.buttons[action] = btn
        ttk.Button(box, text="重新开始", command=self.reset_game).grid(
            row=0, column=3, rowspan=2, padx=(u(12), 0))
        for key, action in [("Up", "up"), ("Down", "down"), ("Left", "left"), ("Right", "right")]:
            self.root.bind(f"<{key}>", lambda event, a=action: self.on_arrow_key(a))

    def _build_presets(self, parent: ttk.Frame) -> None:
        u = self.px
        ttk.Label(parent, text="课件预设（重开后按序列逐步走）", style="Section.TLabel").pack(anchor="w", pady=(u(4), u(6)))
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(anchor="w", pady=(0, u(8)))
        for title, seq in PRESETS:
            ttk.Button(row, text=title, command=lambda s=seq: self.play_preset(s)).pack(side="left", padx=(0, u(6)))

    def _build_learn(self, parent: ttk.Frame) -> None:
        u = self.px
        ttk.Label(parent, text="策略对照（扩展，课堂原程序没有）", style="Section.TLabel").pack(anchor="w", pady=(u(2), u(6)))
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(anchor="w", pady=(0, u(8)))
        ttk.Button(row, text="随机走一局", command=self.play_random).pack(side="left", padx=(0, u(6)))
        ttk.Button(row, text="训练 Q 学习", command=self.train_q).pack(side="left", padx=(0, u(6)))
        ttk.Button(row, text="按贪心走一局", command=self.play_greedy).pack(side="left", padx=(0, u(6)))
        ttk.Checkbutton(row, text="在格子上显示 Q", variable=self.show_q,
                        command=self.draw_board).pack(side="left", padx=(u(8), 0))

    def _build_history(self, parent: ttk.Frame) -> None:
        u = self.px
        ttk.Label(parent, text="交互记录  (s, a, r, s′)", style="Section.TLabel").pack(anchor="w", pady=(0, u(6)))
        table = ttk.Frame(parent, style="Card.TFrame")
        table.pack(fill="both", expand=True)
        columns = ("step", "state", "action", "cand", "next", "reward", "total", "kind")
        self.history = ttk.Treeview(table, columns=columns, show="headings", height=8)
        headings = ("步", "原状态", "动作", "候选", "新状态", "奖励", "累计", "情况")
        widths = (36, 70, 40, 78, 70, 46, 46, 88)
        for name, heading, width in zip(columns, headings, widths):
            self.history.heading(name, text=heading)
            self.history.column(name, width=u(width), anchor="center")
        self.history.tag_configure("alternate", background="#F5F8FB")
        scroll = ttk.Scrollbar(table, orient="vertical", command=self.history.yview)
        self.history.configure(yscrollcommand=scroll.set)
        self.history.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def cell_origin(self, state: tuple[int, int]) -> tuple[float, float]:
        row, col = state
        return self.margin + col * self.cell, self.margin + row * self.cell

    def rounded_rectangle(self, x, y, width, height, fill) -> None:
        r = self.px(8)
        points = [x+r, y, x+width-r, y, x+width, y, x+width, y+r,
                  x+width, y+height-r, x+width, y+height, x+width-r, y+height,
                  x+r, y+height, x, y+height, x, y+height-r, x, y+r, x, y]
        self.canvas.create_polygon(points, smooth=True, splinesteps=20, fill=fill, outline="")

    def draw_board(self) -> None:
        u, c = self.px, self.canvas
        cfg = self.config
        c.delete("all")
        for row in range(cfg.rows):
            c.create_text(self.margin / 2, self.margin + (row + 0.5) * self.cell,
                          text=str(row + 1), fill=MUTED, font=(FONT, -u(12)))
        for col in range(cfg.cols):
            c.create_text(self.margin + (col + 0.5) * self.cell, self.margin / 2,
                          text=str(col + 1), fill=MUTED, font=(FONT, -u(12)))
        looks = {
            "start": ("#E7F1FC", "起点", "#426D9E"),
            "goal": ("#E1F2E9", "终点", "#247752"),
            "trap": ("#FCECEE", "陷阱", "#A54456"),
            "wall": ("#E5EBF2", "墙", MUTED),
            "empty": ("#F4F7FB", "", MUTED),
        }
        for row in range(cfg.rows):
            for col in range(cfg.cols):
                state = (row, col)
                x, y = self.cell_origin(state)
                fill, label, color = looks[cfg.cell_kind(state)]
                self.rounded_rectangle(x + u(3), y + u(3), self.cell - u(6), self.cell - u(6), fill)
                if state == cfg.goal:
                    c.create_line(x + u(32), y + u(16), x + u(32), y + u(51), fill=ACCENT, width=u(3))
                    c.create_polygon(x+u(33), y+u(16), x+u(62), y+u(23),
                                     x+u(52), y+u(37), x+u(33), y+u(31), fill="#3E9E79")
                elif state in cfg.traps:
                    c.create_oval(x+u(18), y+u(23), x+u(66), y+u(51), fill="#C77583", outline="")
                    c.create_oval(x+u(23), y+u(27), x+u(61), y+u(46), fill="#884350", outline="")
                elif state in cfg.walls:
                    for dx, dy, width in [(18, 19, 48), (18, 35, 22), (44, 35, 22)]:
                        self.rounded_rectangle(x + u(dx), y + u(dy), u(width), u(12), "#ADBBCB")
                if label:
                    c.create_text(x + self.cell / 2, y + self.cell - u(14),
                                  text=label, fill=color, font=(FONT, -u(12)))
                if self.show_q.get() and self.q_table is not None and cfg.cell_kind(state) not in {"wall", "goal", "trap"}:
                    qtxt = " ".join(f"{ACTION_NAMES[a]}{self.q_table.q(state, a):.1f}" for a in ("up", "right", "down", "left"))
                    c.create_text(x + self.cell / 2, y + u(14), text=qtxt,
                                  fill="#247C76", font=(FONT, -u(9)))
        self.draw_agent(self.env.state)

    def draw_agent(self, state: tuple[int, int]) -> None:
        row, col = state
        x = self.margin + (col + 0.5) * self.cell
        y = self.margin + row * self.cell + self.px(36)
        self.canvas.create_image(x, y, image=self.avatar)

    def refresh(self) -> None:
        env = self.env
        self.score_text.set(f"{env.total_reward:+d}")
        self.state_text.set(
            f"界面坐标 {fmt_ui(env.state)}     代码坐标 {fmt_code(env.state)}     已走 {env.steps} 步"
        )
        state = "disabled" if env.terminated or self.playing else "normal"
        for button in self.buttons.values():
            button.configure(state=state)
        self.draw_board()

    def move(self, action: str) -> None:
        if self.env.terminated or self.playing:
            return
        self._apply_action(action)

    def _apply_action(self, action: str) -> None:
        env = self.env
        if env.terminated:
            return
        old = env.state
        candidate = env.candidate(old, action)
        next_state, reward, terminated = env.step(action)
        rec = env.last_record
        assert rec is not None

        if env.config.in_bounds(candidate):
            cand_ui = fmt_ui(candidate)
        else:
            cand_ui = f"越界({candidate[0] + 1}, {candidate[1] + 1})"

        self.feedback_text.set(
            f"{fmt_ui(old)} 选「{ACTION_NAMES[action]}」→ 候选 {cand_ui} → 实际停在 {fmt_ui(next_state)}，本步 {reward:+d}"
        )
        if terminated:
            if next_state == env.config.goal:
                msg = f"到达终点。整局 {env.steps} 步，回报 {env.total_reward:+d}。"
            else:
                msg = f"掉入陷阱。整局 {env.steps} 步，回报 {env.total_reward:+d}。"
            self.message_text.set(msg + " 点击「重新开始」再试一局。")
        elif rec.blocked:
            why = "越界" if rec.kind == "bump_edge" else "撞墙"
            self.message_text.set(f"{why}：想去的格子进不去，位置不变，本步仍扣 {env.config.step_reward:+d}，并计一步。")
        else:
            self.message_text.set("走到了普通格子。累计回报是各步即时奖励相加。")

        tags = ("alternate",) if env.steps % 2 else ()
        item = self.history.insert("", "end", tags=tags, values=(
            env.steps,
            fmt_ui(old),
            ACTION_NAMES[action],
            cand_ui,
            fmt_ui(next_state),
            f"{reward:+d}",
            f"{env.total_reward:+d}",
            KIND_CN.get(rec.kind, rec.kind),
        ))
        self.history.see(item)
        self.refresh()

    def on_board_click(self, event) -> None:
        if self.env.terminated or self.playing:
            return
        cfg = self.config
        row = (event.y - self.margin) // self.cell
        col = (event.x - self.margin) // self.cell
        if not (0 <= row < cfg.rows and 0 <= col < cfg.cols):
            return
        delta = (row - self.env.state[0], col - self.env.state[1])
        for action, direction in ACTIONS.items():
            if delta == direction:
                self.move(action)
                return
        self.message_text.set("请点上下左右相邻的一格，或使用方向按钮。点远处不会移动，也不扣分。")

    def on_arrow_key(self, action: str) -> str:
        self.move(action)
        return "break"

    def reset_game(self) -> None:
        self.playing = False
        self.env.reset()
        self.history.delete(*self.history.get_children())
        self.feedback_text.set("尚未行动。小熊猫在起点。")
        self.message_text.set("目标：避开陷阱，尽量少走几步到达右上角终点。")
        self.refresh()

    def play_preset(self, cn_seq: str) -> None:
        self.reset_game()
        self._play_actions(actions_from_cn(cn_seq))

    def play_random(self) -> None:
        import numpy as np
        from .learn import uniform_random
        rng = np.random.default_rng()
        self.reset_game()
        actions = []
        env = GridWorldEnv(self.config)
        for _ in range(100):
            a = uniform_random(rng)
            actions.append(a)
            _, _, done = env.step(a)
            if done:
                break
        self.message_text.set("随机策略：每步四个方向概率都是 25%，走完也不会改变。")
        self._play_actions(actions)

    def train_q(self) -> None:
        from .learn import train_q_learning, greedy_episode
        self.message_text.set("正在按课件公式训练 Q 学习（α=0.5，γ=1，ε=0.1，3000 局）…")
        self.root.update_idletasks()
        table, log = train_q_learning(episodes=3000, alpha=0.5, gamma=1.0, epsilon=0.1, seed=20261129)
        self.q_table = table
        greedy = greedy_episode(table)
        rate = sum(log.reached_goal[-100:]) / 100
        self.show_q.set(True)
        self.draw_board()
        route = "".join(ACTION_NAMES[r.action] for r in greedy.records)
        self.message_text.set(
            f"训练结束。最后 100 局成功率 {rate:.0%}。"
            f"去掉探索后贪心走法：{route}，{greedy.steps} 步，回报 {greedy.total_reward:+d}。"
            "勾选「在格子上显示 Q」可看每个方向的估计。"
        )

    def play_greedy(self) -> None:
        from .learn import greedy_episode, train_q_learning
        if self.q_table is None:
            self.train_q()
        ep = greedy_episode(self.q_table)
        self.reset_game()
        self._play_actions([r.action for r in ep.records])

    def _play_actions(self, actions: list[str]) -> None:
        self.playing = True
        self.refresh()

        def tick(i: int = 0) -> None:
            if i >= len(actions) or self.env.terminated:
                self.playing = False
                self.refresh()
                return
            self._apply_action(actions[i])
            self.playing = True
            self.root.after(280, lambda: tick(i + 1))

        self.root.after(200, lambda: tick(0))


def main() -> None:
    enable_high_dpi()
    root = tk.Tk()
    GridWorldApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
