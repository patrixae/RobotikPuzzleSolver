import unittest

from puzzle_solver.util import plot_placed_puzzle
from puzzle_solver.file_parser import get_sample_1
from puzzle_solver.model import PuzzlePiece
from puzzle_solver.piece_placer.piece_placer import PiecePlacer


class TestEvalPiecePlacerRealData(unittest.TestCase):
    def test_piece_placer(self):
        puzzle = get_sample_1()
        solved_puzzle: list[list[PuzzlePiece]] = list()
        for i in range(5):
            solved_puzzle.append(list())
            for j in range(7):
                solved_puzzle[-1].append(puzzle.pieces[i * 7 + j])

        placed_pieces = PiecePlacer(puzzle, 8).generate_piece_positions(
            solved_puzzle
        )
        plot_placed_puzzle(placed_pieces, puzzle.pieces, "piece-placer-eval-real-data")
