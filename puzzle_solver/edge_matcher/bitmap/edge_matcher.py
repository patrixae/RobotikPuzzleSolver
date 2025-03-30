from ..edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge, Puzzle

class BitmapEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        pass
    
    def match(self, edge: Edge) -> Edge:
        raise Exception("not implemented")

