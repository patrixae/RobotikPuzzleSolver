from dataclasses import dataclass
from typing import Optional, TypeAlias

from piece_context import PieceContext
from piece_match import PieceMatch

class PieceMatcher:
    def __init__(self, edgeMatchMatrix: EdgeMatchMatrix):
        self.edgeMatchMatrix = edgeMatchMatrix

    def match_piece(self, context: PieceContext) -> list[PieceMatch]:
        return []
