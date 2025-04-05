import unittest
from puzzle_solver.test_data.generator import Generator
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher
from puzzle_solver.solver import RingSolver


class TestSolver(unittest.TestCase):
    def test_solves_puzzle(self):
        puzzle = Generator(4, 4).generate()
        piece_matcher = MockPieceMatcher(puzzle)
        solver = RingSolver(piece_matcher)
        # solver.solve(puzzle)
