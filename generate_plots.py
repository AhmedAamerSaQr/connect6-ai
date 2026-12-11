import matplotlib.pyplot as plt
import numpy as np
from Board import Connect6Board
from ai_engine import Connect6AIEngine


def create_benchmark_board(size: int = 10) -> Connect6Board:
    b = Connect6Board(size=size)
    b.place_stone(4, 4, Connect6Board.HUMAN)
    b.place_stone(4, 5, Connect6Board.AI)
    b.place_stone(5, 5, Connect6Board.AI)
    b.place_stone(3, 4, Connect6Board.HUMAN)
    b.place_stone(3, 5, Connect6Board.HUMAN)
    b.place_stone(5, 4, Connect6Board.AI)
    b.place_stone(6, 4, Connect6Board.AI)
    return b


def run_benchmarks():
    depths = [1, 2, 3]
    configs = [
        ("Minimax (H1)", False, 1),
        ("Minimax (H2)", False, 2),
        ("Alpha-Beta (H1)", True, 1),
        ("Alpha-Beta (H2)", True, 2),
    ]

    results = {name: {"time": [], "nodes": [], "pruned": []} for name, _, _ in configs}

    print(f"{'Configuration':<20} | {'Depth':<5} | {'Time (s)':<10} | {'Nodes':<10} | {'Pruned':<8}")
    print("-" * 65)

    for d in depths:
        for name, use_ab, h_id in configs:
            board = create_benchmark_board(size=10)
            engine = Connect6AIEngine(max_depth=d, candidate_radius=2, max_candidates=8)
            engine.choose_move(
                board=board,
                stones_count=2,
                use_alpha_beta=use_ab,
                heuristic_id=h_id,
                depth=d,
            )
            results[name]["time"].append(engine.last_execution_time)
            results[name]["nodes"].append(engine.nodes_visited)
            results[name]["pruned"].append(engine.pruned_count)

            print(
                f"{name:<20} | {d:<5} | {engine.last_execution_time:<10.5f} | "
                f"{engine.nodes_visited:<10} | {engine.pruned_count:<8}"
            )

    return depths, results


def plot_results(depths, results):
    plt.figure(figsize=(8, 5))
    markers = ["o", "s", "^", "D"]
    for idx, (name, data) in enumerate(results.items()):
        plt.plot(depths, data["time"], marker=markers[idx], linewidth=2, label=name)
    plt.title("Execution Time Comparison Across Search Depths")
    plt.xlabel("Search Depth")
    plt.ylabel("Execution Time (seconds)")
    plt.xticks(depths)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig("plot_execution_time.png", dpi=300)
    plt.close()

    plt.figure(figsize=(8, 5))
    for idx, (name, data) in enumerate(results.items()):
        plt.plot(depths, data["nodes"], marker=markers[idx], linewidth=2, label=name)
    plt.title("Nodes Visited Comparison: Minimax vs Alpha-Beta Pruning")
    plt.xlabel("Search Depth")
    plt.ylabel("Number of Nodes Visited")
    plt.xticks(depths)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig("plot_nodes_visited.png", dpi=300)
    plt.close()

    x = np.arange(len(depths))
    width = 0.2
    plt.figure(figsize=(9, 5))
    for idx, (name, data) in enumerate(results.items()):
        offset = (idx - 1.5) * width
        plt.bar(x + offset, data["nodes"], width, label=name)
    plt.title("Search Efficiency by Heuristic & Pruning Strategy")
    plt.xlabel("Search Depth")
    plt.ylabel("Nodes Evaluated")
    plt.xticks(x, [f"Depth {d}" for d in depths])
    plt.grid(axis="y", linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig("plot_heuristic_comparison.png", dpi=300)
    plt.close()

    print("\nSaved plots: plot_execution_time.png, plot_nodes_visited.png, plot_heuristic_comparison.png")


if __name__ == "__main__":
    depths_list, benchmark_data = run_benchmarks()
    plot_results(depths_list, benchmark_data)