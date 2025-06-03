import unittest

from eval.util import plot_placed_puzzle
from puzzle_solver.file_parser import get_sample_1
from puzzle_solver.model import PuzzlePiece
from puzzle_solver.piece_placer.piece_placer import PiecePlacer, LinProgPiecePlacer


class TestEvalPiecePlacerRealData(unittest.TestCase):
    def test_piece_placer(self):
        puzzle_pieces = get_sample_1().pieces
        solved_puzzle: list[list[PuzzlePiece]] = list()
        for i in range(5):
            solved_puzzle.append(list())
            for j in range(7):
                solved_puzzle[-1].append(puzzle_pieces[i * 7 + j])

        placed_pieces = PiecePlacer(puzzle_pieces, 8).generate_piece_positions(
            solved_puzzle
        )
        plot_placed_puzzle(placed_pieces, puzzle_pieces, "piece-placer-eval-real-data")

        placed_pieces = LinProgPiecePlacer(puzzle_pieces).generate_piece_positions(
            solved_puzzle
        )
        plot_placed_puzzle(placed_pieces, puzzle_pieces, "piece-placer-eval-real-data-linprog")

if __name__ == "__main__":
    TestEvalPiecePlacerRealData().test_piece_placer()