import unittest

from eval.util import plot_placed_puzzle
from puzzle_solver.file_parser import get_puzzle_104
from puzzle_solver.model import PuzzlePiece
from puzzle_solver.piece_placer.lin_alg import LinProgPiecePlacer


class TestEvalPiecePlacerRealData(unittest.TestCase):
    def test_piece_placer(self):
        puzzle_pieces = get_puzzle_104().pieces
        solved_puzzle: list[list[PuzzlePiece]] = list()
        for i in range(8):
            solved_puzzle.append(list())
            for j in range(13):
                solved_puzzle[-1].append(puzzle_pieces[i * 13 + j])

        def trans(M):
            return [[M[j][i] for j in reversed(range(len(M)))] for i in range(len(M[0]))]

        solved_puzzle = trans(solved_puzzle)
        for piece_list in solved_puzzle:
            for piece in piece_list:
                piece.rotate_edges()

        placed_pieces = LinProgPiecePlacer(puzzle_pieces).generate_piece_positions(
            solved_puzzle
        )
        plot_placed_puzzle(placed_pieces, puzzle_pieces, "linprog-piece-placer-eval-real-data")
