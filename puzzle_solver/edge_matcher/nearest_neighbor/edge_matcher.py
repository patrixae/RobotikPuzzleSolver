from puzzle_solver.model import Edge, Puzzle
from ..edge_matcher import EdgeMatcher


class NearestEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        pass

    def match(self, edge: Edge) -> Edge:
        raise NotImplementedError

    def straight_edge(self) -> Edge:
        raise NotImplementedError
