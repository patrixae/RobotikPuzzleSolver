import unittest
from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrices, print_edge_match_matrix
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher
from puzzle_solver.edge_matcher.composite_edge_matcher import EdgeMatchingAlgorithm
from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher
from puzzle_solver.solver import backtracking
from test.solver.assert_puzzle_solved import assert_puzzle_solved
from puzzle_solver.file_parser import get_sample_1
from puzzle_solver.model import Puzzle, PuzzlePiece

class TestIntegration(unittest.TestCase):
    def test_integration(self):
        puzzle = get_sample_1()

        # print(f"Pieces in puzzle {len(puzzle)}")

        # for piece in puzzle.pieces:
            # print(f"edges in piece: {len(piece.edges)}")


        solved_puzzle = self.solve(puzzle)
        assert_puzzle_solved(solved_puzzle, 5, 6)

    def solve(self, puzzle: Puzzle) -> list[list[PuzzlePiece]]:
        normalized_puzzle = puzzle.get_normalize()
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.EDGEDISTANCE], normalized_puzzle)
        frame_matrix, inner_matrix = create_edge_match_matrices(
            edge_matcher.match, normalized_puzzle
        )
        print_edge_match_matrix(frame_matrix)

        piece_matcher_frame = MockPieceMatcher(frame_matrix)
        piece_matcher_inner = MockPieceMatcher(inner_matrix)
        straight_edge = piece_matcher_frame.get_straight_edge()
        solver = backtracking.Solver(
            piece_matcher_frame, piece_matcher_inner, normalized_puzzle, straight_edge
        )
        return solver.solve()
