import unittest

from puzzle_solver.test_data import get_puzzle
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher
from puzzle_solver.solver import BottomUpSolver
from test.solver.assert_puzzle_solved import assert_puzzle_solved


class TestSolver(unittest.TestCase):

    def test_get_next_index(self):
        puzzle = get_puzzle(4, 4, 1337)
        piece_matcher = MockPieceMatcher(puzzle)
        solver = BottomUpSolver(
            piece_matcher, puzzle, piece_matcher.get_straight_edge()
        )
        solver.solved = [
            [puzzle.pieces[0], puzzle.pieces[1]]
        ]
        assert (1, 0) == solver.get_next_index_to_solve()

    def test_solves_puzzle(self):
        puzzle = get_puzzle(3, 3, 123)
        piece_matcher = MockPieceMatcher(puzzle)
        solver = BottomUpSolver(piece_matcher, puzzle, piece_matcher.get_straight_edge())

        assert_puzzle_solved(solver.solve(), 3, 3)
