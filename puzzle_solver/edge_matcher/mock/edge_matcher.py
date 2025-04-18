import math
from puzzle_solver.model import Edge, Puzzle
from ..edge_matcher import EdgeMatcher


class MockEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        pass

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """Mock piece matching. Will only work for generated data"""
        return math.exp(-sum(p.length() for p in (edge1 - edge2).points))

    def straight_edge(self) -> Edge:
        raise NotImplementedError
