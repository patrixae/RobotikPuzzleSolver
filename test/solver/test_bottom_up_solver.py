import unittest
from puzzle_solver.test_data.generator import Generator
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher
from puzzle_solver.solver import BottomUpSolver
from test.solver.assert_puzzle_solved import assert_puzzle_solved


class TestSolver(unittest.TestCase):

    def test_get_next_index(self):
        puzzle = Generator(4, 4).generate()
        piece_matcher = MockPieceMatcher(puzzle)
        solver = BottomUpSolver(piece_matcher, puzzle, piece_matcher.get_straight_edge())
        solver.solved = [
            [puzzle.pieces[0], puzzle.pieces[1]]
        ]
        assert (1, 0) == solver.get_next_index_to_solve()


    def test_solves_puzzle(self):
        puzzle = Generator(3, 3).generate()
        puzzle.shuffle()
        piece_matcher = MockPieceMatcher(puzzle)
        solver = BottomUpSolver(piece_matcher, puzzle, piece_matcher.get_straight_edge())
        # todo can be reenabled once https://gitlab.lrz.de/robotikss25/loesung/-/issues/18 is merged
        # assert_puzzle_solved(solver.solve(), 3, 3)
