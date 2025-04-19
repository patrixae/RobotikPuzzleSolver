import unittest
from puzzle_solver.test_data import get_puzzle
from puzzle_solver.piece_matcher import PieceContext
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher


class TestMockPieceMatcher(unittest.TestCase):
    def test_matches_piece(self):
        puzzle = get_puzzle(3, 3, 5)
        _ = puzzle.pieces[4] # top
        _ = puzzle.pieces[1] # bottom

        piece_matcher = MockPieceMatcher(puzzle)
        piece_matcher.match_piece(PieceContext())
