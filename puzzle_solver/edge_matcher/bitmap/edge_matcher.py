from puzzle_solver.model import Edge, Puzzle
from .. import EdgeMatchMatrix
from ..edge_matcher import EdgeMatcher


class BitmapEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle: Puzzle = puzzle
        self.edgeMatchMatrix: EdgeMatchMatrix = EdgeMatchMatrix([edge.id for edge in self.puzzle.get_edges()])

    def match(self, edge: Edge) -> Edge:
        raise NotImplementedError

    def straight_edge(self) -> Edge:
        pass
