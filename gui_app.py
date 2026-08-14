"""走子 · 成阵（小豆）同屏双人 — CustomTkinter 外壳入口。"""

import tkinter as tk

import customtkinter as ctk

from board.gui import BoardPanel

APP_NAME = "走子 · 成阵（小豆）— 同屏双人"

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class HotseatApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_NAME)
        self.geometry("620x780")
        self.minsize(580, 720)

        board_host = tk.Frame(self, bg="#f5f0e6")
        board_host.pack(fill="both", expand=True, padx=16, pady=16)
        self.board_panel = BoardPanel(board_host, cell_size=88)
        self.board_panel.pack(expand=True)


if __name__ == "__main__":
    app = HotseatApp()
    app.mainloop()
