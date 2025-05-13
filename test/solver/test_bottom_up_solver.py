from copy import deepcopy
import unittest

from test.solver.assert_puzzle_solved import assert_puzzle_solved
from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher
from puzzle_solver.edge_matcher.composite_edge_matcher import EdgeMatchingAlgorithm
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.piece_matcher.piece_matcher import PieceMatcher
from puzzle_solver.test_data import get_puzzle
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher
from puzzle_solver.solver import BottomUpSolver
from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrix


def get_piece_matcher(puzzle: Puzzle) -> PieceMatcher:
    edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK], puzzle)
    edge_match_matrix = create_edge_match_matrix(edge_matcher.match, deepcopy(puzzle))
    return MockPieceMatcher(edge_match_matrix)


class TestSolver(unittest.TestCase):

    def test_get_next_index(self):
        puzzle = get_puzzle(4, 4, 1337)
        piece_matcher = get_piece_matcher(puzzle)
        solver = BottomUpSolver(
            piece_matcher, puzzle, piece_matcher.get_straight_edge()
        )
        solver.solved = [[puzzle.pieces[0], puzzle.pieces[1]]]
        assert (1, 0) == solver.get_next_index_to_solve()

    def test_solves_puzzle(self):
        puzzle = get_puzzle(3, 3, 123)
        puzzle.get_normalize()
        piece_matcher = get_piece_matcher(puzzle)
        solver = BottomUpSolver(
            piece_matcher, puzzle, piece_matcher.get_straight_edge()
        )

        assert_puzzle_solved(solver.solve(), 3, 3)
