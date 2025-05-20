import math
from puzzle_solver.model import Edge
from puzzle_solver.model.puzzle import Puzzle
from ..edge_matcher import EdgeMatcher


class MockEdgeMatcher(EdgeMatcher):
    def match(self, edge1: Edge, edge2: Edge) -> float:
        """Mock edge matching. Will only work for generated data"""
        return math.exp(-sum(p.length() for p in (edge1 - edge2).points))

    def straight_edge(self) -> Edge:
        raise NotImplementedError

    def setup(self, puzzle: Puzzle) -> None:
        pass
