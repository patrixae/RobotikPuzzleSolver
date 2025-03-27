from dataclasses import dataclass
from typing import Optional, TypeAlias

from piece_context import PieceContext

class PieceMatcher:
    def __init__(self, edgeMatchMatrix: EdgeMatchMatrix):
        self.edgeMatchMatrix = edgeMatchMatrix

    def match_piece(self, context: PieceContext) -> list[Propability]:
        return []
