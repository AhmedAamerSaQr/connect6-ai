import tkinter as tk
from tkinter import messagebox
from Board import Connect6Board


class Connect6UI:
    def __init__(self, root: tk.Tk, on_human_move, on_new_game, on_restart):
        self.root = root
        self.on_human_move = on_human_move
        self.on_new_game = on_new_game
        self.on_restart = on_restart

        self.root.title("Intelligent Connect-6")
        self.board_size = 19
        self.cell_size = 26
        self.margin = 24
        self.board = None
        self.selected_cells = []
        self.input_enabled = False
        self.required_stones_callback = None

        self._build_controls()
        self._build_canvas()
        self._build_footer()

    def _build_controls(self):
        top_frame = tk.Frame(self.root, padx=10, pady=8)
        top_frame.pack(side=tk.TOP, fill=tk.X)

        tk.Label(top_frame, text="Board Size (6-25):", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.size_var = tk.StringVar(value="19")
        self.size_entry = tk.Entry(top_frame, textvariable=self.size_var, width=4, font=("Arial", 10))
        self.size_entry.pack(side=tk.LEFT, padx=(4, 12))

        tk.Label(top_frame, text="Heuristic:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.heuristic_var = tk.StringVar(value="1")
        heuristic_menu = tk.OptionMenu(top_frame, self.heuristic_var, "1", "2")
        heuristic_menu.pack(side=tk.LEFT, padx=(4, 12))

        tk.Label(top_frame, text="Algorithm:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="Alpha-Beta")
        algo_menu = tk.OptionMenu(top_frame, self.algo_var, "Alpha-Beta", "Minimax")
        algo_menu.pack(side=tk.LEFT, padx=(4, 12))

        tk.Label(top_frame, text="Depth:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.depth_var = tk.StringVar(value="2")
        depth_menu = tk.OptionMenu(top_frame, self.depth_var, "1", "2", "3")
        depth_menu.pack(side=tk.LEFT, padx=(4, 12))

        self.apply_btn = tk.Button(
            top_frame,
            text="Apply & New Game",
            bg="#1E6FD9",
            fg="white",
            font=("Arial", 9, "bold"),
            padx=8,
            command=self._handle_new_game,
        )
        self.apply_btn.pack(side=tk.LEFT, padx=4)

    def _build_canvas(self):
        total_px = self.margin * 2 + (self.board_size - 1) * self.cell_size
        self.canvas = tk.Canvas(
            self.root,
            width=total_px,
            height=total_px,
            bg="#E3BE75",
            highlightthickness=0,
        )
        self.canvas.pack(padx=6, pady=2)
        self.canvas.bind("<Button-1>", self._handle_click)

    def _build_footer(self):
        footer_frame = tk.Frame(self.root, pady=6)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_var = tk.StringVar(value="Human's turn - stones left: 1")
        status_label = tk.Label(footer_frame, textvariable=self.status_var, font=("Arial", 11))
        status_label.pack(side=tk.TOP)

        self.stats_var = tk.StringVar(value="AI Stats: waiting for AI move...")
        stats_label = tk.Label(footer_frame, textvariable=self.stats_var, font=("Arial", 9), fg="#555555")
        stats_label.pack(side=tk.TOP, pady=(2, 4))

        self.restart_btn = tk.Button(
            footer_frame,
            text="Restart",
            font=("Arial", 9),
            padx=10,
            command=self._handle_restart,
        )
        self.restart_btn.pack(side=tk.TOP)

    def get_settings(self):
        raw_size = self.size_var.get().strip()
        if not raw_size.isdigit():
            messagebox.showerror("Invalid Size", "Please enter a valid number between 6 and 25.")
            return None
        size = int(raw_size)
        if size < 6 or size > 25:
            messagebox.showerror("Invalid Size", "Board size must be between 6 and 25.")
            return None

        use_alpha_beta = self.algo_var.get() == "Alpha-Beta"
        heuristic_id = int(self.heuristic_var.get())
        depth = int(self.depth_var.get())
        return size, use_alpha_beta, heuristic_id, depth

    def _handle_new_game(self):
        settings = self.get_settings()
        if settings is None:
            return
        size, use_alpha_beta, heuristic_id, depth = settings
        self.selected_cells = []
        self.on_new_game(size, use_alpha_beta, heuristic_id, depth)

    def _handle_restart(self):
        self.selected_cells = []
        self.on_restart()

    def set_board(self, board: Connect6Board):
        self.board = board
        self.board_size = board.size
        if self.board_size <= 10:
            self.cell_size = 44
        elif self.board_size <= 15:
            self.cell_size = 34
        elif self.board_size <= 20:
            self.cell_size = 26
        else:
            self.cell_size = 22

        total_px = self.margin * 2 + (self.board_size - 1) * self.cell_size
        self.canvas.config(width=total_px, height=total_px)
        self.render()

    def set_status(self, text: str):
        self.status_var.set(text)
        self.root.update_idletasks()

    def set_stats(self, text: str):
        self.stats_var.set(text)
        self.root.update_idletasks()

    def set_input_enabled(self, enabled: bool):
        self.input_enabled = enabled
        if not enabled:
            self.selected_cells = []

    def set_required_stones_callback(self, callback):
        self.required_stones_callback = callback

    def get_required_stones(self):
        if self.required_stones_callback:
            return self.required_stones_callback()
        return 2

    def _handle_click(self, event):
        if not self.input_enabled or self.board is None:
            return

        col = round((event.x - self.margin) / self.cell_size)
        row = round((event.y - self.margin) / self.cell_size)

        if not self.board.is_valid_move(row, col):
            return

        required_stones = self.get_required_stones()

        if (row, col) in self.selected_cells:
            self.selected_cells.remove((row, col))
            remaining = required_stones - len(self.selected_cells)
            self.set_status(f"Human's turn - stones left: {remaining}")
            self.render()
            return

        if len(self.selected_cells) < required_stones:
            self.selected_cells.append((row, col))
            remaining = required_stones - len(self.selected_cells)
            if remaining > 0:
                self.set_status(f"Human's turn - stones left: {remaining}")
            self.render()

        if len(self.selected_cells) == required_stones:
            chosen = list(self.selected_cells)
            self.selected_cells = []
            self.set_input_enabled(False)
            self.on_human_move(chosen)

    def render(self):
        self.canvas.delete("all")
        if self.board is None:
            return

        n = self.board.size
        end_pos = self.margin + (n - 1) * self.cell_size

        for i in range(n):
            pos = self.margin + i * self.cell_size
            self.canvas.create_line(self.margin, pos, end_pos, pos, fill="#2B2112")
            self.canvas.create_line(pos, self.margin, pos, end_pos, fill="#2B2112")

        r_stone = max(5, int(self.cell_size * 0.36))
        for r in range(n):
            for c in range(n):
                cell = self.board.grid[r][c]
                if cell != Connect6Board.EMPTY:
                    cx = self.margin + c * self.cell_size
                    cy = self.margin + r * self.cell_size
                    fill_color = "#111111" if cell == Connect6Board.HUMAN else "#F8F8F8"
                    outline_color = "#000000" if cell == Connect6Board.HUMAN else "#333333"
                    self.canvas.create_oval(
                        cx - r_stone,
                        cy - r_stone,
                        cx + r_stone,
                        cy + r_stone,
                        fill=fill_color,
                        outline=outline_color,
                        width=2,
                    )

        for r, c in self.selected_cells:
            cx = self.margin + c * self.cell_size
            cy = self.margin + r * self.cell_size
            self.canvas.create_oval(
                cx - r_stone,
                cy - r_stone,
                cx + r_stone,
                cy + r_stone,
                outline="#D92626",
                width=2,
            )

    def show_game_over(self, title: str, message: str):
        messagebox.showinfo(title, message)