from abc import ABC, abstractmethod
from .piece_context import PieceContext
from .piece_match_result import PieceMatchResult


class PieceMatcher(ABC):
    @abstractmethod
    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        """Match a piece to all other matching pieces"""

    @property
    @abstractmethod
    def piece_count(self) -> int:
        """return piece count"""
