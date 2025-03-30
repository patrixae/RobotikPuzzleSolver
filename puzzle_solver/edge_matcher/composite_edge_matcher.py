from enum import Enum

from .bitmap.edge_matcher import BitmapEdgeMatcher
from .nearest_neighbor.edge_matcher import NearestEdgeMatcher
from puzzle_solver.model import Puzzle, Edge
from .edge_matcher import EdgeMatcher

class EdgeMatchingAlgorithm(Enum):
    BITMAP = "BITMAP"
    NEAREST_NEIGHBOR = "NEAREST_NEIGHBOR"

def instantiate(alg: EdgeMatchingAlgorithm, puzzle: Puzzle) -> EdgeMatcher:
    match EdgeMatchingAlgorithm(alg):
        case EdgeMatchingAlgorithm.BITMAP:
            return BitmapEdgeMatcher(puzzle)
        case EdgeMatchingAlgorithm.NEAREST_NEIGHBOR:
            return NearestEdgeMatcher(puzzle)
        case _:
            raise ValueError(f"Unknonw instantiation type {alg}")


class CompositeEdgeMatcher(EdgeMatcher):
    def __init__(self, chosen_algs: list[EdgeMatchingAlgorithm], puzzle: Puzzle):
        if chosen_algs is None:
            chosen_algs = [ opt.value for opt in EdgeMatchingAlgorithm ]

        self.edge_matcher = [ instantiate(alg, puzzle) for alg in chosen_algs ]

    def match(self, edge: Edge) -> Edge:
        raise Exception("not implemented")
