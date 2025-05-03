import unittest
from puzzle_solver.test_data import get_puzzle
from puzzle_solver.piece_matcher import PieceContext
from .test_bottom_up_solver import get_piece_matcher


class TestMockPieceMatcher(unittest.TestCase):
    def test_matches_piece(self):
        puzzle = get_puzzle(3, 3, 5)
        _ = puzzle.pieces[4]  # top
        _ = puzzle.pieces[1]  # bottom
        puzzle.get_normalize()
        piece_matcher = get_piece_matcher(puzzle)
        piece_matcher.match_piece(PieceContext(), None)
