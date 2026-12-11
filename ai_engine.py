import time
from Board import Connect6Board


class Connect6AIEngine:
    def __init__(
        self,
        ai_player: int = Connect6Board.AI,
        human_player: int = Connect6Board.HUMAN,
        max_depth: int = 2,
        candidate_radius: int = 2,
        max_candidates: int = 12,
    ):
        self.ai_player = ai_player
        self.human_player = human_player
        self.max_depth = max_depth
        self.candidate_radius = candidate_radius
        self.max_candidates = max_candidates
        self.nodes_visited = 0
        self.pruned_count = 0
        self.last_execution_time = 0.0

    def reset_stats(self):
        self.nodes_visited = 0
        self.pruned_count = 0
        self.last_execution_time = 0.0

    def _evaluate_line_window(self, window, player: int, opponent: int, weights: dict) -> float:
        player_count = window.count(player)
        opponent_count = window.count(opponent)

        if player_count > 0 and opponent_count > 0:
            return 0.0
        if player_count == 0 and opponent_count == 0:
            return 0.0

        if opponent_count == 0:
            return float(weights.get(player_count, 0.0))

        return -float(weights.get(opponent_count, 0.0))

    def _score_board_with_weights(self, board: Connect6Board, weights: dict) -> float:
        winner = board.check_winner()
        if winner == self.ai_player:
            return 1000000.0
        if winner == self.human_player:
            return -1000000.0

        size = board.size
        grid = board.grid
        total_score = 0.0
        window_len = 6

        for r in range(size):
            for c in range(size):
                if c + window_len <= size:
                    win = [grid[r][c + k] for k in range(window_len)]
                    total_score += self._evaluate_line_window(win, self.ai_player, self.human_player, weights)
                if r + window_len <= size:
                    win = [grid[r + k][c] for k in range(window_len)]
                    total_score += self._evaluate_line_window(win, self.ai_player, self.human_player, weights)
                if r + window_len <= size and c + window_len <= size:
                    win = [grid[r + k][c + k] for k in range(window_len)]
                    total_score += self._evaluate_line_window(win, self.ai_player, self.human_player, weights)
                if r + window_len <= size and c - window_len + 1 >= 0:
                    win = [grid[r + k][c - k] for k in range(window_len)]
                    total_score += self._evaluate_line_window(win, self.ai_player, self.human_player, weights)

        return total_score

    def heuristic_1(self, board: Connect6Board) -> float:
        weights = {
            1: 1.0,
            2: 12.0,
            3: 90.0,
            4: 700.0,
            5: 8000.0,
            6: 1000000.0,
        }
        return self._score_board_with_weights(board, weights)

    def heuristic_2(self, board: Connect6Board) -> float:
        winner = board.check_winner()
        if winner == self.ai_player:
            return 1000000.0
        if winner == self.human_player:
            return -1000000.0

        size = board.size
        grid = board.grid
        attack_weights = {
            1: 1.0,
            2: 10.0,
            3: 75.0,
            4: 600.0,
            5: 7500.0,
            6: 1000000.0,
        }
        defense_weights = {
            1: 1.5,
            2: 20.0,
            3: 160.0,
            4: 1800.0,
            5: 25000.0,
            6: 1000000.0,
        }

        total_score = 0.0
        window_len = 6

        for r in range(size):
            for c in range(size):
                windows = []
                if c + window_len <= size:
                    windows.append([grid[r][c + k] for k in range(window_len)])
                if r + window_len <= size:
                    windows.append([grid[r + k][c] for k in range(window_len)])
                if r + window_len <= size and c + window_len <= size:
                    windows.append([grid[r + k][c + k] for k in range(window_len)])
                if r + window_len <= size and c - window_len + 1 >= 0:
                    windows.append([grid[r + k][c - k] for k in range(window_len)])

                for win in windows:
                    ai_cnt = win.count(self.ai_player)
                    hu_cnt = win.count(self.human_player)
                    if ai_cnt > 0 and hu_cnt == 0:
                        total_score += float(attack_weights.get(ai_cnt, 0.0))
                    elif hu_cnt > 0 and ai_cnt == 0:
                        total_score -= float(defense_weights.get(hu_cnt, 0.0))

        return total_score

    def evaluate(self, board: Connect6Board, heuristic_id: int = 1) -> float:
        if heuristic_id == 2:
            return self.heuristic_2(board)
        return self.heuristic_1(board)

    def get_candidate_cells(self, board: Connect6Board):
        size = board.size
        occupied = []
        for r in range(size):
            for c in range(size):
                if board.grid[r][c] != Connect6Board.EMPTY:
                    occupied.append((r, c))

        if not occupied:
            center = size // 2
            return [(center, center)]

        candidates_set = set()
        for orow, ocol in occupied:
            for dr in range(-self.candidate_radius, self.candidate_radius + 1):
                for dc in range(-self.candidate_radius, self.candidate_radius + 1):
                    nr, nc = orow + dr, ocol + dc
                    if board.is_valid_move(nr, nc):
                        candidates_set.add((nr, nc))

        if not candidates_set:
            return board.get_empty_cells()[: self.max_candidates]

        center = size // 2
        ordered = sorted(
            candidates_set,
            key=lambda pos: abs(pos[0] - center) + abs(pos[1] - center),
        )
        return ordered[: self.max_candidates]

    def generate_move_actions(self, board: Connect6Board, stones_count: int):
        cells = self.get_candidate_cells(board)
        if not cells:
            return []

        if stones_count <= 1 or len(cells) == 1:
            return [[cell] for cell in cells]

        actions = []
        n = len(cells)
        for i in range(n):
            for j in range(i + 1, n):
                actions.append([cells[i], cells[j]])
        return actions

    def _apply_action(self, board: Connect6Board, action, player: int) -> Connect6Board:
        next_board = board.clone()
        for r, c in action:
            next_board.place_stone(r, c, player)
        return next_board

    def minimax(
        self,
        board: Connect6Board,
        depth: int,
        is_maximizing: bool,
        heuristic_id: int = 1,
        stones_per_turn: int = 2,
    ) -> float:
        self.nodes_visited += 1

        winner = board.check_winner()
        if winner == self.ai_player:
            return 1000000.0 + depth * 1000.0
        if winner == self.human_player:
            return -1000000.0 - depth * 1000.0
        if board.is_full() or depth == 0:
            return self.evaluate(board, heuristic_id)

        if is_maximizing:
            best_val = float("-inf")
            actions = self.generate_move_actions(board, stones_per_turn)
            if not actions:
                return self.evaluate(board, heuristic_id)
            for action in actions:
                next_board = self._apply_action(board, action, self.ai_player)
                val = self.minimax(next_board, depth - 1, False, heuristic_id, stones_per_turn)
                if val > best_val:
                    best_val = val
            return best_val
        else:
            best_val = float("inf")
            actions = self.generate_move_actions(board, stones_per_turn)
            if not actions:
                return self.evaluate(board, heuristic_id)
            for action in actions:
                next_board = self._apply_action(board, action, self.human_player)
                val = self.minimax(next_board, depth - 1, True, heuristic_id, stones_per_turn)
                if val < best_val:
                    best_val = val
            return best_val

    def alpha_beta(
        self,
        board: Connect6Board,
        depth: int,
        alpha: float,
        beta: float,
        is_maximizing: bool,
        heuristic_id: int = 1,
        stones_per_turn: int = 2,
    ) -> float:
        self.nodes_visited += 1

        winner = board.check_winner()
        if winner == self.ai_player:
            return 1000000.0 + depth * 1000.0
        if winner == self.human_player:
            return -1000000.0 - depth * 1000.0
        if board.is_full() or depth == 0:
            return self.evaluate(board, heuristic_id)

        if is_maximizing:
            value = float("-inf")
            actions = self.generate_move_actions(board, stones_per_turn)
            if not actions:
                return self.evaluate(board, heuristic_id)
            for action in actions:
                next_board = self._apply_action(board, action, self.ai_player)
                score = self.alpha_beta(
                    next_board, depth - 1, alpha, beta, False, heuristic_id, stones_per_turn
                )
                if score > value:
                    value = score
                if value > alpha:
                    alpha = value
                if alpha >= beta:
                    self.pruned_count += 1
                    break
            return value
        else:
            value = float("inf")
            actions = self.generate_move_actions(board, stones_per_turn)
            if not actions:
                return self.evaluate(board, heuristic_id)
            for action in actions:
                next_board = self._apply_action(board, action, self.human_player)
                score = self.alpha_beta(
                    next_board, depth - 1, alpha, beta, True, heuristic_id, stones_per_turn
                )
                if score < value:
                    value = score
                if value < beta:
                    beta = value
                if alpha >= beta:
                    self.pruned_count += 1
                    break
            return value

    def choose_move(
        self,
        board: Connect6Board,
        stones_count: int = 2,
        use_alpha_beta: bool = True,
        heuristic_id: int = 1,
        depth: int = None,
    ):
        self.reset_stats()
        start_time = time.perf_counter()

        search_depth = self.max_depth if depth is None else depth
        actions = self.generate_move_actions(board, stones_count)

        if not actions:
            self.last_execution_time = time.perf_counter() - start_time
            return []

        best_action = actions[0]
        best_score = float("-inf")
        alpha = float("-inf")
        beta = float("inf")

        for action in actions:
            next_board = self._apply_action(board, action, self.ai_player)
            if use_alpha_beta:
                score = self.alpha_beta(
                    next_board,
                    search_depth - 1,
                    alpha,
                    beta,
                    False,
                    heuristic_id=heuristic_id,
                    stones_per_turn=2,
                )
                if score > best_score:
                    best_score = score
                    best_action = action
                if best_score > alpha:
                    alpha = best_score
            else:
                score = self.minimax(
                    next_board,
                    search_depth - 1,
                    False,
                    heuristic_id=heuristic_id,
                    stones_per_turn=2,
                )
                if score > best_score:
                    best_score = score
                    best_action = action

        self.last_execution_time = time.perf_counter() - start_time
        return best_action