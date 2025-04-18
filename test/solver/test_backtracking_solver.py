import unittest
from puzzle_solver.test_data import get_puzzle
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher
from puzzle_solver.solver.backtracking.solver import Solver
from test.solver.assert_puzzle_solved import assert_puzzle_solved

class TestSolver(unittest.TestCase):
    def test_frame_solver(self):
        puzzle = get_puzzle(4, 4, 734)
        piece_matcher = MockPieceMatcher(puzzle)
        solver: Solver = Solver(piece_matcher, puzzle, piece_matcher.get_straight_edge())

        assert len(solver.frame_solver.corner_pieces) == 4

