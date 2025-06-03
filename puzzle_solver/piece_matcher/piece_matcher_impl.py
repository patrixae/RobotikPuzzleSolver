from puzzle_solver.edge_matcher import EdgeMatcher
from .piece_matcher import PieceMatcher
from .piece_context import PieceContext
from .piece_match_result import PieceMatchResult


class PieceMatcherImpl(PieceMatcher):
    def __init__(self, edge_matcher: EdgeMatcher):
        self.edge_matcher = edge_matcher

    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        raise NotImplementedError

    @property
    def edge_count(self) -> int:
        raise NotImplementedError

    @property
    def piece_count(self) -> int:
        raise NotImplementedError
