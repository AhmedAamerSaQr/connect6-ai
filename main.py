import tkinter as tk
from Board import Connect6Board
from ai_engine import Connect6AIEngine
from ui_tkinter import Connect6UI


class Connect6Controller:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.board = None
        self.engine = None
        self.board_size = 19
        self.use_alpha_beta = True
        self.heuristic_id = 1
        self.depth = 2
        self.is_first_move_of_game = True
        self.game_over = False

        self.ui = Connect6UI(
            root=self.root,
            on_human_move=self.handle_human_move,
            on_new_game=self.start_new_game,
            on_restart=self.restart_game,
        )
        self.ui.set_required_stones_callback(self.get_human_stones_count)
        self.start_new_game(self.board_size, self.use_alpha_beta, self.heuristic_id, self.depth)

    def get_human_stones_count(self) -> int:
        if self.is_first_move_of_game:
            return 1
        return 2

    def start_new_game(self, size: int, use_alpha_beta: bool, heuristic_id: int, depth: int):
        self.board_size = size
        self.use_alpha_beta = use_alpha_beta
        self.heuristic_id = heuristic_id
        self.depth = depth
        self.board = Connect6Board(size=size)
        self.engine = Connect6AIEngine(
            ai_player=Connect6Board.AI,
            human_player=Connect6Board.HUMAN,
            max_depth=depth,
        )
        self.is_first_move_of_game = True
        self.game_over = False

        self.ui.set_board(self.board)
        self.ui.set_input_enabled(True)
        self.ui.set_status("Human's turn - stones left: 1")
        self.ui.set_stats("AI Stats: waiting for AI move...")

    def restart_game(self):
        self.start_new_game(self.board_size, self.use_alpha_beta, self.heuristic_id, self.depth)

    def _check_game_end(self) -> bool:
        winner = self.board.check_winner()
        if winner == Connect6Board.HUMAN:
            self.game_over = True
            self.ui.set_input_enabled(False)
            self.ui.set_status("Game Over: Human wins!")
            self.ui.show_game_over("Game Over", "Human (Black) wins with 6 stones in a row!")
            return True
        if winner == Connect6Board.AI:
            self.game_over = True
            self.ui.set_input_enabled(False)
            self.ui.set_status("Game Over: AI wins!")
            self.ui.show_game_over("Game Over", "AI (White) wins with 6 stones in a row!")
            return True
        if self.board.is_full():
            self.game_over = True
            self.ui.set_input_enabled(False)
            self.ui.set_status("Game Over: Draw!")
            self.ui.show_game_over("Game Over", "The board is full. It is a draw!")
            return True
        return False

    def handle_human_move(self, moves):
        if self.game_over or self.board is None:
            return

        for r, c in moves:
            if not self.board.place_stone(r, c, Connect6Board.HUMAN):
                self.ui.set_input_enabled(True)
                return

        self.is_first_move_of_game = False
        self.ui.render()

        if self._check_game_end():
            return

        self.ui.set_status("AI is thinking...")
        self.root.after(50, self._perform_ai_turn)

    def _perform_ai_turn(self):
        if self.game_over or self.board is None or self.engine is None:
            return

        ai_moves = self.engine.choose_move(
            board=self.board,
            stones_count=2,
            use_alpha_beta=self.use_alpha_beta,
            heuristic_id=self.heuristic_id,
            depth=self.depth,
        )

        for r, c in ai_moves:
            self.board.place_stone(r, c, Connect6Board.AI)

        algo_name = "Alpha-Beta" if self.use_alpha_beta else "Minimax"
        self.ui.set_stats(
            f"AI Stats ({algo_name}, H{self.heuristic_id}, D{self.depth}): "
            f"Nodes={self.engine.nodes_visited}, Pruned={self.engine.pruned_count}, "
            f"Time={self.engine.last_execution_time:.4f}s"
        )
        self.ui.render()

        if self._check_game_end():
            return

        self.ui.set_input_enabled(True)
        self.ui.set_status("Human's turn - stones left: 2")


def main():
    root = tk.Tk()
    Connect6Controller(root)
    root.mainloop()


if __name__ == "__main__":
    main()