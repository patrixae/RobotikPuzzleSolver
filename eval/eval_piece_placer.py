import random
import unittest
import matplotlib.pyplot as plot

from eval.util import save_plot
from puzzle_solver.model import PuzzlePiece
from puzzle_solver.piece_placer import PlacedPiece
from puzzle_solver.piece_placer.piece_placer import PiecePlacer, LinProgPiecePlacer
from puzzle_solver.test_data.generator import Generator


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

    save_plot(fig, "piece-placer-eval")
    plot.close(fig)


class TestEvalPiecePlacer(unittest.TestCase):
    def test_piece_placer(self):
        random.seed(42)
        rows, cols = 20, 20  # Adjust these values as needed
        puzzle_pieces = Generator(rows, cols).generate().pieces
        solved_puzzle: list[list[PuzzlePiece]] = []
        for row_index in range(rows - 1, -1, -1):
            solved_puzzle.append([])
            for col_index in range(cols):
                solved_puzzle[-1].append(puzzle_pieces[row_index * cols + col_index])

        placed_pieces = PiecePlacer(puzzle_pieces, 0.0).generate_piece_positions(solved_puzzle)

        # placed_pieces = PiecePlacer(puzzle_pieces, 0.25).generate_piece_positions(solved_puzzle)
        # placed_pieces = LinProgPiecePlacer(puzzle_pieces).generate_piece_positions(solved_puzzle)
        plot_placed_puzzle(placed_pieces, puzzle_pieces)
