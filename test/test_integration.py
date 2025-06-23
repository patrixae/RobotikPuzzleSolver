import unittest
from copy import deepcopy

from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrices
from puzzle_solver.piece_matcher.piece_matcher import PieceMatcher
from puzzle_solver.edge_matcher.edge_match_algorithm import EdgeMatchingAlgorithm
from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher
from puzzle_solver.piece_placer.lin_alg import LinProgPiecePlacer
from puzzle_solver.solver.backtracking.solver import Solver
from test.solver.assert_puzzle_solved import assert_sample1
from puzzle_solver.file_parser import get_puzzle_104
from puzzle_solver.model import Puzzle, PuzzlePiece
from eval.util import plot_placed_puzzle


class TestIntegration(unittest.TestCase):
    def test_integration(self):
        puzzle = get_puzzle_104()
        og_puzzle = deepcopy(puzzle)
        solved_puzzle = self.solve(puzzle)
        assert_sample1(solved_puzzle)
        solved_puzzle = list(reversed(solved_puzzle))
        piece_placer = LinProgPiecePlacer(og_puzzle.pieces)
        placed_pieces = piece_placer.generate_piece_positions(solved_puzzle)
        plot_placed_puzzle(placed_pieces, og_puzzle.pieces, "integration_test")

    def solve(self, puzzle: Puzzle) -> list[list[PuzzlePiece]]:
        normalized_puzzle = puzzle.get_normalize()
        edge_matcher = CompositeEdgeMatcher(
            [EdgeMatchingAlgorithm.BITMAP_IMAGE], normalized_puzzle
        )
        frame_matrix, inner_matrix = create_edge_match_matrices(
            edge_matcher.match, normalized_puzzle
        )

        piece_matcher_frame = PieceMatcher(frame_matrix, puzzle)
        piece_matcher_inner = PieceMatcher(inner_matrix, puzzle)
        straight_edge = piece_matcher_frame.get_straight_edge()
        solver = Solver(
            piece_matcher_frame, piece_matcher_inner, normalized_puzzle, straight_edge
        )
        return solver.solve()
