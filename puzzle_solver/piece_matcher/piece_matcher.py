from abc import ABC, abstractmethod
from piece_matcher.piece_context import PieceContext
from piece_matcher.piece_match_result import PieceMatchResult


class PieceMatcher(ABC):
    @abstractmethod
    def match_piece(self, context: PieceContext, limit: int | None) -> list[PieceMatchResult]:
        """Match a piece to all other matching pieces"""
