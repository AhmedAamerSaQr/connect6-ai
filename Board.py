class Connect6Board:
    EMPTY = 0
    HUMAN = 1
    AI = 2

    def __init__(self, size: int = 19):
        if size < 6:
            raise ValueError("Board size must be at least 6 for Connect-6.")
        self.size = size
        self.grid = [[self.EMPTY for _ in range(size)] for _ in range(size)]

    def is_valid_move(self, row: int, col: int) -> bool:
        return (
            0 <= row < self.size
            and 0 <= col < self.size
            and self.grid[row][col] == self.EMPTY
        )

    def place_stone(self, row: int, col: int, player: int) -> bool:
        if player not in (self.HUMAN, self.AI):
            return False
        if not self.is_valid_move(row, col):
            return False
        self.grid[row][col] = player
        return True

    def get_empty_cells(self):
        return [
            (r, c)
            for r in range(self.size)
            for c in range(self.size)
            if self.grid[r][c] == self.EMPTY
        ]

    def is_full(self) -> bool:
        return all(cell != self.EMPTY for row in self.grid for cell in row)

    def _count_in_direction(self, row: int, col: int, dr: int, dc: int, player: int) -> int:
        count = 0
        r, c = row, col
        while 0 <= r < self.size and 0 <= c < self.size and self.grid[r][c] == player:
            count += 1
            r += dr
            c += dc
        return count

    def check_winner(self) -> int:
        directions = [
            (0, 1),
            (1, 0),
            (1, 1),
            (1, -1),
        ]

        for r in range(self.size):
            for c in range(self.size):
                player = self.grid[r][c]
                if player == self.EMPTY:
                    continue
                for dr, dc in directions:
                    prev_r, prev_c = r - dr, c - dc
                    if 0 <= prev_r < self.size and 0 <= prev_c < self.size and self.grid[prev_r][prev_c] == player:
                        continue
                    if self._count_in_direction(r, c, dr, dc, player) >= 6:
                        return player

        return self.EMPTY

    def clone(self):
        copied = Connect6Board(self.size)
        copied.grid = [row[:] for row in self.grid]
        return copied