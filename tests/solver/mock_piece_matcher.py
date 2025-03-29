import math
from copy import deepcopy
from dataclasses import dataclass
from typing import Optional, TypeAlias

from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.model.edge import Edge
from puzzle_solver.piece_matcher.piece_context import PieceContext
from puzzle_solver.piece_matcher.piece_match_result import PieceMatchResult

class MockPieceMatcher:
    def __init__(self, puzzle: Puzzle):
        self.puzzle = deepcopy(puzzle)
        self.puzzle.normalize()

    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        for edge in context:
            print(edge)

    
    def compare_edge(e1: Edge, e2: Edge) -> float:
        diff = e1 - e2
        return math.exp(-sum(diff.points))
