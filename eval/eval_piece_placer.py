import os
import random
import unittest
import matplotlib.pyplot as plot

from puzzle_solver.model import PuzzlePiece
from puzzle_solver.piece_placer import PlacedPiece
from puzzle_solver.piece_placer.piece_placer import generate_piece_positions
from puzzle_solver.test_data.generator import Generator


def save_plot(fig, filename: str, dpi: int = 100):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base_dir, f"../test_results/{filename}.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, bbox_inches="tight", dpi=dpi)
    print(f"File written: {path}")


def plot_placed_puzzle(placed_pieces: dict[str, PlacedPiece], pieces: list[PuzzlePiece]):
    fig, ax = plot.subplots(figsize=(16, 12))

    for (id, placed_piece) in placed_pieces.items():
        piece = [x for x in pieces if x.id == id][0]
        middle_point = piece.get_middle_point()
        x_shift = placed_piece.x - middle_point.x
        y_shift = placed_piece.y - middle_point.y
        for edge in piece.edges:
            edge.rotate_points(middle_point, placed_piece.angle)
            x, y = zip(*edge.get_edge_coordinates())
            x = [i + x_shift for i in x]
            y = [i + y_shift for i in y]
            plot.scatter(x, y, s=5)

    save_plot(fig, f"piece-placer-eval")
    plot.close(fig)


class TestEvalPiecePlacer(unittest.TestCase):
    def test_piece_placer(self):
        random.seed(42)
        puzzle_pieces = Generator(9, 9).generate().pieces
        solved_puzzle: list[list[tuple[PuzzlePiece, float]]] = list()
        for i in range(8, -1, -1):
            solved_puzzle.append(list())
            for j in range(9):
                solved_puzzle[-1].append((puzzle_pieces[i * 9 + j], 0))

        placed_pieces = generate_piece_positions(puzzle_pieces, solved_puzzle, 0.25)
        plot_placed_puzzle(placed_pieces, puzzle_pieces)

