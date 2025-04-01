from .piece_matcher import PieceMatcher
from .piece_context import PieceContext
from .piece_match_result import PieceMatchResult
from puzzle_solver.edge_matcher import EdgeMatcher


class PieceMatcherImpl(PieceMatcher):
    def __init__(self, edge_matcher: EdgeMatcher):
        self.edge_matcher = edge_matcher

    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        raise Exception("not implemented")
