from enum import Enum

from puzzle_solver.edge_matcher import bitmap
from puzzle_solver.edge_matcher import nearest_neighbor
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.model.edge import Edge

class EdgeMatchingAlgorithm(Enum):
    BITMAP = "BITMAP"
    NEAREST_NEIGHBOR = "NEAREST_NEIGHBOR"

def instantiate(alg: EdgeMatchingAlgorithm, puzzle: Puzzle):
    match EdgeMatchingAlgorithm(alg):
        case EdgeMatchingAlgorithm.BITMAP:
            return bitmap.edge_matcher.EdgeMatcher()
        case EdgeMatchingAlgorithm.NEAREST_NEIGHBOR:
            return nearest_neighbor.edge_matcher.EdgeMatcher()
        case _:
            raise ValueError(f"Unknonw instantiation type {alg}")


class EdgeMatcher:
    def __init__(self, chosen_algs: list(EdgeMatchingAlgorithm), ):
        if chosen_algs is None:
            chosen_algs = [ opt.value for opt in EdgeMatchingAlgorithm ]

        self.edge_matcher = [ instantiate(alg) for alg in chosen_algs ]

    def match(self, edge: Edge)->Edge:
        return self.edge_matcher.match(edge)
