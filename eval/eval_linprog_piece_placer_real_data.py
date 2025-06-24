import unittest

from eval.util import plot_placed_puzzle
from puzzle_solver.file_parser import get_puzzle_104
from puzzle_solver.model import PuzzlePiece
from puzzle_solver.piece_placer.lin_alg import LinProgPiecePlacer

import random
import math
import copy

class TestEvalPiecePlacerRealData(unittest.TestCase):
    def test_piece_placer(self):
        puzzle = get_puzzle_104()
        solved_puzzle: list[list[PuzzlePiece]] = list()

        piece_angles = {}

        for i in range(8):
            solved_puzzle.append(list())
            for j in range(13):
                piece = puzzle.pieces[i * 13 + j]

                # apply slight rotations
                angle = math.radians(random.uniform(-5, 5))
                piece.rotate_points(angle)
                piece_angles[piece.id] = angle

                solved_puzzle[-1].append(piece)

        single_placed_pieces = LinProgPiecePlacer(puzzle).generate_piece_positions(
            solved_puzzle, 1
        )

        iteratively_placed_pieces = LinProgPiecePlacer(puzzle).generate_piece_positions(
            solved_puzzle, 10
        )

        for piece_id, angle in piece_angles.items():
            print(f"Placed piece {piece_id} at angle {math.degrees(angle)} degrees: {math.degrees(single_placed_pieces[piece_id].angle)} vs {math.degrees(iteratively_placed_pieces[piece_id].angle)}")

        plot_placed_puzzle(single_placed_pieces, puzzle, "linprog-piece-placer-eval-real-data-1")
        plot_placed_puzzle(iteratively_placed_pieces, puzzle, "linprog-piece-placer-eval-real-data-2")

if __name__ == "__main__":
    TestEvalPiecePlacerRealData().test_piece_placer()