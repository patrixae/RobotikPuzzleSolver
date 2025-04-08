from puzzle_solver.edge_matcher import EdgeMatcher
from .piece_matcher import PieceMatcher
from .piece_context import PieceContext
from .piece_match_result import PieceMatchResult


class PieceMatcherImpl(PieceMatcher):
    def __init__(self, edge_match_matrix: EdgeMatchMatrix, puzzle: Puzzle):
        self.edge_matcher = edge_matcher

    def match_piece(self, context: PieceContext, limit = -1) -> list[PieceMatchResult]:
        raise NotImplementedError
