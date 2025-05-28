import random
import unittest

from eval.util import plot_placed_puzzle
from puzzle_solver.model import PuzzlePiece
from puzzle_solver.piece_placer.piece_placer import PiecePlacer
from puzzle_solver.test_data.generator import Generator


class TestEvalPiecePlacer(unittest.TestCase):
    def test_piece_placer(self):
        random.seed(42)
        puzzle_pieces = Generator(9, 9).generate().pieces
        solved_puzzle: list[list[PuzzlePiece]] = list()
        for i in range(8, -1, -1):
            solved_puzzle.append(list())
            for j in range(9):
                solved_puzzle[-1].append(puzzle_pieces[i * 9 + j])

        placed_pieces = PiecePlacer(puzzle_pieces, 0.25).generate_piece_positions(
            solved_puzzle
        )
        plot_placed_puzzle(placed_pieces, puzzle_pieces, "piece-placer-eval")
