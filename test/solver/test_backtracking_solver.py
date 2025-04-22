import random
import unittest
from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrices
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher
from puzzle_solver.edge_matcher.composite_edge_matcher import EdgeMatchingAlgorithm
from puzzle_solver.solver.backtracking.solver import Solver
from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher
from test.solver.assert_puzzle_solved import assert_puzzle_solved
from puzzle_solver.test_data.generator.generator import Generator


class TestSolver(unittest.TestCase):
    def test_frame_solver(self):
        random.seed(1337)
        dim_x, dim_y = 5, 5
        puzzle = Generator(dim_x, dim_y).generate()
        normalized_puzzle = puzzle.normalize()
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK])
        frame_matrix, inner_matrix = create_edge_match_matrices(
            edge_matcher.match, normalized_puzzle
        )
        piece_matcher_frame, piece_matcher_inner = MockPieceMatcher(
            frame_matrix
        ), MockPieceMatcher(inner_matrix)
        straight_edge = piece_matcher_frame.get_straight_edge()
        solver: Solver = Solver(
            piece_matcher_frame, piece_matcher_inner, normalized_puzzle, straight_edge
        )
        assert_puzzle_solved(solver.solve(), dim_x, dim_y)
