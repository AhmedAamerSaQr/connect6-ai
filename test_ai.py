from Board import Connect6Board
from ai_engine import Connect6AIEngine


def run_ai_tests():
    b = Connect6Board(size=8)
    b.place_stone(3, 3, Connect6Board.HUMAN)
    b.place_stone(3, 4, Connect6Board.HUMAN)
    b.place_stone(3, 5, Connect6Board.HUMAN)

    engine = Connect6AIEngine(max_depth=2, max_candidates=8)

    move_mm_h1 = engine.choose_move(b, stones_count=2, use_alpha_beta=False, heuristic_id=1)
    mm_h1_nodes = engine.nodes_visited
    mm_h1_time = engine.last_execution_time

    move_ab_h1 = engine.choose_move(b, stones_count=2, use_alpha_beta=True, heuristic_id=1)
    ab_h1_nodes = engine.nodes_visited
    ab_h1_pruned = engine.pruned_count
    ab_h1_time = engine.last_execution_time

    move_ab_h2 = engine.choose_move(b, stones_count=2, use_alpha_beta=True, heuristic_id=2)
    ab_h2_nodes = engine.nodes_visited

    assert len(move_mm_h1) == 2
    assert len(move_ab_h1) == 2
    assert len(move_ab_h2) == 2
    assert mm_h1_nodes > 0
    assert ab_h1_nodes > 0
    assert ab_h2_nodes > 0

    print("Minimax H1 move:", move_mm_h1, "nodes:", mm_h1_nodes, "time:", round(mm_h1_time, 4))
    print("AlphaBeta H1 move:", move_ab_h1, "nodes:", ab_h1_nodes, "pruned:", ab_h1_pruned, "time:", round(ab_h1_time, 4))
    print("AlphaBeta H2 move:", move_ab_h2, "nodes:", ab_h2_nodes)


if __name__ == "__main__":
    run_ai_tests()