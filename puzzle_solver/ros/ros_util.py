from copy import deepcopy

from puzzle_solver.edge_matcher import (
    CompositeEdgeMatcher,
    EdgeMatchingAlgorithm,
    create_edge_match_matrices,
)
from puzzle_solver.model import Puzzle, PuzzlePiece
from puzzle_solver.piece_matcher import PieceMatcher
from puzzle_solver.piece_placer import PlacedPiece
from puzzle_solver.piece_placer.piece_placer import PiecePlacer
from puzzle_solver.solver.backtracking.solver import Solver


def solve(puzzle: Puzzle) -> tuple[dict[str, PlacedPiece], float, float]:
    original_puzzle = deepcopy(puzzle)
    puzzle = puzzle.get_normalize()
    edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.BITMAP_IMAGE], puzzle)
    frame_matrix, inner_matrix = create_edge_match_matrices(edge_matcher.match, puzzle)
    piece_matcher_frame = PieceMatcher(frame_matrix, puzzle)
    piece_matcher_inner = PieceMatcher(inner_matrix, puzzle)
    straight_edge = piece_matcher_frame.get_straight_edge()
    solver = Solver(piece_matcher_frame, piece_matcher_inner, puzzle, straight_edge)
    solved_puzzle: list[list[PuzzlePiece]] = solver.solve()
    solved_puzzle = list(reversed(solved_puzzle))
    piece_placer = PiecePlacer(original_puzzle, 8)
    placed_pieces = piece_placer.generate_piece_positions(solved_puzzle)
    return placed_pieces, piece_placer.width, piece_placer.height
