import logging
from enum import Enum

from puzzle_solver.model import Edge
from .bitmap.edge_matcher import BitmapEdgeMatcher
from .bitmap_image.edge_matcher import ImageBitmapEdgeMatcher
from .frechet.edge_matcher import FrechetEdgeMatcher
from .hausdorff.edge_matcher import HausdorffEdgeMatcher
from .euclidean.edge_matcher import MaxPointDistanceEdgeMatcher
from .mock.edge_matcher import MockEdgeMatcher
from .edge_matcher import EdgeMatcher


class EdgeMatchingAlgorithm(Enum):
    """Enum containing the available Algorithms"""

    MOCK = "MOCK"
    NEAREST_NEIGHBOR = "NEAREST_NEIGHBOR"
    BITMAP = "BITMAP"
    BITMAP_IMAGE = "BITMAP_IMAGE"
    HAUSDORFF = "HAUSDORFF"
    FRECHET = "FRECHET"


def instantiate(alg: EdgeMatchingAlgorithm) -> EdgeMatcher:
    """Returns the corresponding EdgeMatcher"""
    match EdgeMatchingAlgorithm(alg):
        case EdgeMatchingAlgorithm.MOCK:
            logging.warning("Mock EdgeMatcher used")
            return MockEdgeMatcher()
        case EdgeMatchingAlgorithm.BITMAP:
            return BitmapEdgeMatcher()
        case EdgeMatchingAlgorithm.BITMAP_IMAGE:
            return ImageBitmapEdgeMatcher()
        case EdgeMatchingAlgorithm.FRECHET:
            return FrechetEdgeMatcher()
        case EdgeMatchingAlgorithm.HAUSDORFF:
            return HausdorffEdgeMatcher()
        case EdgeMatchingAlgorithm.NEAREST_NEIGHBOR:
            return MaxPointDistanceEdgeMatcher()
        case _:
            raise ValueError(f"Unknown instantiation type {alg}")


class CompositeEdgeMatcher(EdgeMatcher):
    def __init__(self, chosen_algs: list[EdgeMatchingAlgorithm]):
        if not chosen_algs:
            chosen_algs = list(EdgeMatchingAlgorithm)

        self.edge_matcher = [instantiate(alg) for alg in chosen_algs]

    def match(self, edge1: Edge, edge2: Edge) -> float:
        res = [matcher.match(edge1, edge2) for matcher in self.edge_matcher]
        return sum(res) / len(res)  # Replace in case a weighted approach is wanted

    def straight_edge(self) -> Edge:
        raise NotImplementedError
