import os
import matplotlib.pyplot as plot

from puzzle_solver.model import PuzzlePiece
from puzzle_solver.piece_placer import PlacedPiece


def save_plot(fig, filename: str, dpi: int = 100):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base_dir, f"../test_results/{filename}.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, bbox_inches="tight", dpi=dpi)
    print(f"File written: {path}")


def plot_placed_puzzle(placed_pieces: dict[str, PlacedPiece], pieces: list[PuzzlePiece], filename: str):
    fig, ax = plot.subplots(figsize=(16, 12))

    for (id, placed_piece) in placed_pieces.items():
        piece = [x for x in pieces if x.id == id][0]
        middle_point = piece.get_middle_point()
        x_shift = placed_piece.x - middle_point.x
        y_shift = placed_piece.y - middle_point.y
        x_list = []
        y_list = []
        for edge in piece.edges:
            edge.rotate_points(middle_point, placed_piece.angle)
            x, y = zip(*edge.get_edge_coordinates())
            x_list.extend([i + x_shift for i in x])
            y_list.extend([i + y_shift for i in y])
        ax.scatter(x_list, y_list, s=5)
    #ax.invert_yaxis()
    ax.grid(True)
    ax.set_aspect('equal', adjustable='box')

    save_plot(fig, filename)
    plot.close(fig)
