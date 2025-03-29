import unittest
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.piece_matcher.piece_context import PieceContext
from puzzle_solver.test_data.generator import Generator
from .mock_piece_matcher import MockPieceMatcher
from puzzle_solver.solver import Solver

class TestSolver(unittest.TestCase):
    def test_solves_puzzle(self):
        puzzle = Generator(4,4).generate()
        piece_matcher = MockPieceMatcher(puzzle)
        piece_matcher.match_piece(PieceContext(None, None, None, None))
        Solver(piece_matcher)
