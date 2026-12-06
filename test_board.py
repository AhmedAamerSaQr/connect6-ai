from Board import Connect6Board


def run_tests():
    b = Connect6Board(size=10)
    assert b.is_valid_move(0, 0) is True
    assert b.place_stone(0, 0, Connect6Board.HUMAN) is True
    assert b.place_stone(0, 0, Connect6Board.AI) is False
    assert b.is_valid_move(10, 5) is False
    assert b.check_winner() == Connect6Board.EMPTY

    b_horiz = Connect6Board(size=8)
    for col in range(6):
        b_horiz.place_stone(3, col, Connect6Board.HUMAN)
    assert b_horiz.check_winner() == Connect6Board.HUMAN

    b_vert = Connect6Board(size=8)
    for row in range(1, 7):
        b_vert.place_stone(row, 4, Connect6Board.AI)
    assert b_vert.check_winner() == Connect6Board.AI

    b_diag = Connect6Board(size=8)
    for i in range(6):
        b_diag.place_stone(i, i, Connect6Board.HUMAN)
    assert b_diag.check_winner() == Connect6Board.HUMAN

    b_copy = b_diag.clone()
    b_copy.place_stone(7, 7, Connect6Board.AI)
    assert b_diag.grid[7][7] == Connect6Board.EMPTY

    print("All board tests passed successfully!")


if __name__ == "__main__":
    run_tests()