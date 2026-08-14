"""Tkinter 界面：同屏双人落子 / 走子 / 小豆成阵吃子。"""

from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox

from board.model import (
    BLACK,
    EMPTY,
    WHITE,
    SIDE_LABELS,
    GamePhase,
    GameState,
)

COLOR_TITLE = "#3d2f0a"
COLOR_SUBTITLE = "#8a7340"
COLOR_FRAME = "#6b4f1d"
COLOR_CELL = "#dcb35c"
COLOR_HINT_MOVE = "#c8e6a0"
COLOR_HINT_CAPTURE = "#f0b0a8"
COLOR_BLACK = "#1a1a1a"
COLOR_BLACK_BORDER = "#000000"
COLOR_WHITE = "#f5f5f5"
COLOR_WHITE_BORDER = "#666666"
COLOR_LEGEND = "#5c4a1f"
COLOR_HINT = "#a89870"
COLOR_XIAODOU = "#d23f31"
COLOR_PAGE_BG = "#f5f0e6"
COLOR_STATUS_ERR = "#a05020"
COLOR_BTN = "#6b4f1d"
COLOR_BTN_FG = "#ffffff"

CELL_SIZE = 96
CELL_GAP = 4
PIECE_MARGIN = 0.11

XIAODOU_MESSAGE = "成阵（小豆）"


class BoardPanel(tk.Frame):
    """同屏双人对局面板。"""

    def __init__(self, master: tk.Misc, *, cell_size: int = CELL_SIZE) -> None:
        super().__init__(master, bg=COLOR_PAGE_BG)
        self.cell_size = cell_size
        self.game = GameState()

        self._title_font = tkfont.Font(family="Microsoft YaHei UI", size=16, weight="bold")
        self._subtitle_font = tkfont.Font(family="Microsoft YaHei UI", size=10)
        self._body_font = tkfont.Font(family="Microsoft YaHei UI", size=10)
        self._hint_font = tkfont.Font(family="Microsoft YaHei UI", size=9)
        self._status_font = tkfont.Font(family="Microsoft YaHei UI", size=12, weight="bold")

        self._cell_canvases: list[list[tk.Canvas]] = []
        self._build_ui()
        self._render_board()
        self._refresh_status()

    def _build_ui(self) -> None:
        pad = 16
        container = tk.Frame(self, bg=COLOR_PAGE_BG, padx=pad, pady=pad)
        container.pack()

        header = tk.Frame(container, bg=COLOR_PAGE_BG)
        header.pack(pady=(0, 18))
        tk.Label(
            header,
            text="走子 · 成阵（小豆）",
            font=self._title_font,
            fg=COLOR_TITLE,
            bg=COLOR_PAGE_BG,
        ).pack()
        tk.Label(
            header,
            text="同屏双人 · 落子 → 走子 → 2×2 方块成阵吃子 · 对方少于 4 子则胜",
            font=self._subtitle_font,
            fg=COLOR_SUBTITLE,
            bg=COLOR_PAGE_BG,
        ).pack(pady=(6, 0))

        board_outer = tk.Frame(container, bg=COLOR_FRAME, padx=6, pady=6)
        board_outer.pack()

        board_grid = tk.Frame(board_outer, bg=COLOR_FRAME)
        board_grid.pack()

        size = self.game.size
        for row in range(size):
            row_canvases: list[tk.Canvas] = []
            for col in range(size):
                canvas = tk.Canvas(
                    board_grid,
                    width=self.cell_size,
                    height=self.cell_size,
                    bg=COLOR_CELL,
                    highlightthickness=0,
                    cursor="hand2",
                )
                canvas.grid(row=row, column=col, padx=CELL_GAP // 2, pady=CELL_GAP // 2)
                canvas.bind(
                    "<Button-1>",
                    lambda _e, r=row, c=col: self._on_cell_click(r, c),
                )
                row_canvases.append(canvas)
            self._cell_canvases.append(row_canvases)

        legend = tk.Frame(container, bg=COLOR_PAGE_BG)
        legend.pack(pady=(18, 0))
        self._add_legend_item(legend, BLACK, "黑子")
        self._add_legend_item(legend, WHITE, "白子")
        self._add_legend_item(legend, EMPTY, "空位")

        self.status_var = tk.StringVar(value="请落子")
        self.status_label = tk.Label(
            container,
            textvariable=self.status_var,
            font=self._status_font,
            fg=COLOR_TITLE,
            bg="#ffffff",
            padx=14,
            pady=8,
            relief=tk.FLAT,
        )
        self.status_label.pack(pady=(14, 0))

        btn_row = tk.Frame(container, bg=COLOR_PAGE_BG)
        btn_row.pack(pady=(14, 0))
        tk.Button(
            btn_row,
            text="新局",
            font=self._body_font,
            bg=COLOR_BTN,
            fg=COLOR_BTN_FG,
            activebackground="#8a6a2e",
            activeforeground=COLOR_BTN_FG,
            relief=tk.FLAT,
            padx=18,
            pady=6,
            cursor="hand2",
            command=self._new_game,
        ).pack()

        tk.Label(
            container,
            text="落子满额后走子 · 同色 2×2 成阵须吃对方一子 · 同机轮流操作",
            font=self._hint_font,
            fg=COLOR_HINT,
            bg=COLOR_PAGE_BG,
        ).pack(pady=(16, 0))

    def _add_legend_item(self, parent: tk.Frame, state: int, label: str) -> None:
        item = tk.Frame(parent, bg=COLOR_PAGE_BG)
        item.pack(side=tk.LEFT, padx=16)

        demo = tk.Canvas(item, width=28, height=28, bg=COLOR_PAGE_BG, highlightthickness=0)
        demo.pack(side=tk.LEFT, padx=(0, 6))
        self._draw_cell_state(demo, state, size=28)

        tk.Label(
            item,
            text=label,
            font=self._body_font,
            fg=COLOR_LEGEND,
            bg=COLOR_PAGE_BG,
        ).pack(side=tk.LEFT)

    def _new_game(self) -> None:
        self.game.reset()
        self._render_board()
        self._refresh_status()

    def _on_cell_click(self, row: int, col: int) -> None:
        result = self.game.handle_click(row, col)
        self._render_board()
        if self.game.xiaodou_cells:
            self._highlight_xiaodou()
        self._refresh_status(hint=result.message, error=result.error)

        if result.formed_xiaodou:
            messagebox.showinfo("成阵", f"{SIDE_LABELS[self.game.current_side]}{XIAODOU_MESSAGE}")
        if result.game_over and self.game.winner is not None:
            messagebox.showinfo("终局", result.message)

    def _refresh_status(self, *, hint: str | None = None, error: bool = False) -> None:
        if self.game.phase == GamePhase.GAME_OVER:
            text = self.game.status_hint()
            color = COLOR_XIAODOU
        elif error and hint:
            text = hint
            color = COLOR_STATUS_ERR
        elif hint and not error:
            if self.game.phase == GamePhase.CAPTURE:
                text = hint
                color = COLOR_XIAODOU
            else:
                text = hint
                color = COLOR_TITLE
        else:
            text = self.game.status_hint()
            color = COLOR_XIAODOU if self.game.phase == GamePhase.CAPTURE else COLOR_TITLE

        self.status_var.set(text)
        self.status_label.configure(fg=color)

    def _render_board(self) -> None:
        move_hints = self.game.neighbor_empties() if self.game.phase == GamePhase.MOVE else set()
        capture_hints = self.game.capturable_cells()
        size = self.game.size
        for row in range(size):
            for col in range(size):
                self._render_cell(
                    row,
                    col,
                    highlight_move=(row, col) in move_hints,
                    highlight_capture=(row, col) in capture_hints,
                )

    def _render_cell(
        self,
        row: int,
        col: int,
        *,
        highlight_move: bool = False,
        highlight_capture: bool = False,
    ) -> None:
        canvas = self._cell_canvases[row][col]
        if highlight_capture:
            bg = COLOR_HINT_CAPTURE
        elif highlight_move:
            bg = COLOR_HINT_MOVE
        else:
            bg = COLOR_CELL
        canvas.configure(bg=bg)
        self._draw_cell_state(canvas, self.game.board[row][col], size=self.cell_size, bg=bg)

        if self.game.selected == (row, col):
            margin = int(self.cell_size * 0.04)
            canvas.create_oval(
                margin,
                margin,
                self.cell_size - margin,
                self.cell_size - margin,
                outline="#e8a317",
                width=4,
            )

    def _highlight_xiaodou(self) -> None:
        if not self.game.xiaodou_cells:
            return
        for row, col in self.game.xiaodou_cells:
            canvas = self._cell_canvases[row][col]
            margin = int(self.cell_size * 0.04)
            canvas.create_oval(
                margin,
                margin,
                self.cell_size - margin,
                self.cell_size - margin,
                outline=COLOR_XIAODOU,
                width=4,
            )

    def _draw_cell_state(
        self,
        canvas: tk.Canvas,
        state: int,
        size: int,
        bg: str | None = None,
    ) -> None:
        canvas.delete("all")
        fill = bg or canvas.cget("bg")
        canvas.create_rectangle(0, 0, size, size, fill=fill, outline="")

        if state == EMPTY:
            if size <= 30:
                canvas.create_rectangle(
                    2,
                    2,
                    size - 2,
                    size - 2,
                    fill=COLOR_CELL,
                    outline="#8b6914",
                    width=2,
                )
            return

        margin = int(size * PIECE_MARGIN)
        x1, y1 = margin, margin
        x2, y2 = size - margin, size - margin
        if state == BLACK:
            fill_c, outline_c = COLOR_BLACK, COLOR_BLACK_BORDER
        else:
            fill_c, outline_c = COLOR_WHITE, COLOR_WHITE_BORDER
        canvas.create_oval(
            x1,
            y1,
            x2,
            y2,
            fill=fill_c,
            outline=outline_c,
            width=2,
        )


class BoardApp(tk.Tk):
    """独立窗口版同屏双人对局。"""

    def __init__(self) -> None:
        super().__init__()
        self.title("走子 · 成阵（小豆）— 同屏双人")
        self.resizable(False, False)
        self.configure(bg=COLOR_PAGE_BG)
        BoardPanel(self).pack()


def run() -> None:
    app = BoardApp()
    app.mainloop()


if __name__ == "__main__":
    run()
