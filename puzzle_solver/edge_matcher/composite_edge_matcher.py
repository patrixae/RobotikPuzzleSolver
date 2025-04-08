import logging
from enum import Enum

from puzzle_solver.model import Puzzle, Edge
from .bitmap.edge_matcher import BitmapEdgeMatcher
from .nearest_neighbor.edge_matcher import NearestEdgeMatcher
from .mock.edge_matcher import MockEdgeMatcher
from .edge_matcher import EdgeMatcher
from .edge_match_matrix import EdgeMatchMatrixes, create_edge_match_matrixes


class EdgeMatchingAlgorithm(Enum):
    """Enum containing the available Algorithms"""

    MOCK = "MOCK"
    BITMAP = "BITMAP"
    NEAREST_NEIGHBOR = "NEAREST_NEIGHBOR"


def instantiate(alg: EdgeMatchingAlgorithm, puzzle: Puzzle) -> EdgeMatcher:
    """Returns the corresponding EdgeMatcher"""
    match EdgeMatchingAlgorithm(alg):
        case EdgeMatchingAlgorithm.MOCK:
            logging.warning("Mock EdgeMatcher used")
            return MockEdgeMatcher(puzzle)
        case EdgeMatchingAlgorithm.BITMAP:
            return BitmapEdgeMatcher(puzzle)
        case EdgeMatchingAlgorithm.NEAREST_NEIGHBOR:
            return NearestEdgeMatcher(puzzle)
        case _:
            raise ValueError(f"Unknown instantiation type {alg}")


class CompositeEdgeMatcher(EdgeMatcher):
    def __init__(self, chosen_algs: list[EdgeMatchingAlgorithm], puzzle: Puzzle):
        self.puzzle = puzzle
        if not chosen_algs:
            chosen_algs = list(EdgeMatchingAlgorithm)

        self.edge_matcher = [instantiate(alg, puzzle) for alg in chosen_algs]

    def match(self, edge1: Edge, edge2: Edge) -> float:
        res = [matcher.match(edge1, edge2) for matcher in self.edge_matcher]
        return sum(res) / len(res)  # Replace in case a weighted approach is wanted

    def get_edge_match_matrixes(self) -> EdgeMatchMatrixes:
        return create_edge_match_matrixes(self.match, self.puzzle)
