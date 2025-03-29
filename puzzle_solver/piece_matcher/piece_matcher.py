from dataclasses import dataclass
from typing import Optional, TypeAlias

from .piece_context import PieceContext
from .piece_match_result import PieceMatchResult
from puzzle_solver.solver import EdgeMatchMatrix

class PieceMatcher:
    def __init__(self, edgeMatchMatrix: EdgeMatchMatrix):
        self.edgeMatchMatrix = edgeMatchMatrix

    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        return []
