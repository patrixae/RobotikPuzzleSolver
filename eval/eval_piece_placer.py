import random
import unittest

from eval.util import plot_placed_puzzle
from puzzle_solver.model import PuzzlePiece
from puzzle_solver.piece_placer import PlacedPiece
from puzzle_solver.piece_placer.piece_placer import PiecePlacer, LinProgPiecePlacer
from puzzle_solver.test_data.generator import Generator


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


        placed_pieces = LinProgPiecePlacer(puzzle_pieces).generate_piece_positions(solved_puzzle)
        plot_placed_puzzle(placed_pieces, puzzle_pieces, "piece-placer-eval")
