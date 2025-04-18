from puzzle_solver.model import Edge, Puzzle
from ..edge_matcher import EdgeMatcher


class NearestEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        pass

    def match(self, edge1: Edge, edge2: Edge) -> float:
        raise NotImplementedError

    def straight_edge(self) -> Edge:
        raise NotImplementedError
