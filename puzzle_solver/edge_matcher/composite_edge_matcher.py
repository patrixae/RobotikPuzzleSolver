import logging

from puzzle_solver.edge_matcher.edge_match_algorithm import EdgeMatchingAlgorithm
from puzzle_solver.model import Edge
from puzzle_solver.model.puzzle import Puzzle
from .bitmap.edge_matcher import BitmapEdgeMatcher
from .bitmap_image.edge_matcher import ImageBitmapEdgeMatcher
from .frechet.edge_matcher import FrechetEdgeMatcher
from .hausdorff.edge_matcher import HausdorffEdgeMatcher
from .euclidean.edge_matcher import EuclideanEdgeMatcher
from .edge_distance.edge_matcher import EdgeDistanceEdgeMatcher
from .mock.edge_matcher import MockEdgeMatcher
from .edge_matcher import EdgeMatcher


def instantiate(alg: EdgeMatchingAlgorithm, puzzle: Puzzle) -> EdgeMatcher:
    """Returns the corresponding EdgeMatcher"""
    # pylint: disable=too-many-return-statements
    match EdgeMatchingAlgorithm(alg):
        case EdgeMatchingAlgorithm.MOCK:
            logging.warning("Mock EdgeMatcher used")
            return MockEdgeMatcher()
        case EdgeMatchingAlgorithm.BITMAP:
            return BitmapEdgeMatcher()
        case EdgeMatchingAlgorithm.BITMAP_IMAGE:
            return ImageBitmapEdgeMatcher(puzzle=puzzle)
        case EdgeMatchingAlgorithm.FRECHET:
            return FrechetEdgeMatcher()
        case EdgeMatchingAlgorithm.HAUSDORFF:
            return HausdorffEdgeMatcher()
        case EdgeMatchingAlgorithm.EUCLIDEAN:
            return EuclideanEdgeMatcher(puzzle.get_edges())
        case EdgeMatchingAlgorithm.EDGEDISTANCE:
            return EdgeDistanceEdgeMatcher(puzzle)
        case _:
            raise ValueError(f"Unknown instantiation type {alg}")


class CompositeEdgeMatcher(EdgeMatcher):
    def __init__(self, chosen_algs: list[EdgeMatchingAlgorithm], puzzle: Puzzle):
        self.chosen_algs = chosen_algs if chosen_algs else list(EdgeMatchingAlgorithm)
        self.edge_matcher = [instantiate(alg, puzzle) for alg in chosen_algs]

    def match(self, edge1: Edge, edge2: Edge) -> float:
        if len(self.edge_matcher) == 1:
            return self.edge_matcher[0].match(edge1, edge2)  # return bitmap_image

        if len(self.edge_matcher) >= 2:
            # Get scores from both algorithms
            bitmap_score = self.edge_matcher[0].match(edge1, edge2)
            euclidean_score = self.edge_matcher[1].match(edge1, edge2)

            # Calculate agreement between the algorithms
            agreement = self._calculate_agreement(euclidean_score, bitmap_score)

            # Adaptive weight adjustment based on agreement
            euclidean_weight, bitmap_weight = self._get_adaptive_weights(agreement)

            # Weighted combination
            final_score = euclidean_weight * euclidean_score + bitmap_weight * bitmap_score

            return final_score

        return 0.0

    def _calculate_agreement(self, score1: float, score2: float) -> float:
        """
        Calculate the agreenesss: 1.0 = perfect agreement, 0.0 = complete disagreement
        """
        # Handle edge cases
        if score1 == 0 and score2 == 0:
            return 1.0  # agreement

        if score1 == 0 or score2 == 0:
            return 0.0  # disagreement

        max_score = max(score1, score2)
        min_score = min(score1, score2)

        return min_score / max_score if max_score > 0 else 0.0

    def _get_adaptive_weights(self, agreement: float) -> tuple[float, float]:
        """
        Get adaptive weights based on algorithm agreement
        Returns (euclidean_weight, bitmap_weight)
        """
        if agreement > 0.85:
            # High agreement, can trust Euclidean
            euclidean_weight = 0.6
            bitmap_weight = 0.4

        elif agreement < 0.5:
            # Low agreement, trust the accurate Bitmap more
            euclidean_weight = 0.2
            bitmap_weight = 0.8

        else:
            # Medium agreement, use eval-based weights
            # Eval: Euclidean 83.16%, Bitmap 89.3%
            euclidean_weight = 0.3
            bitmap_weight = 0.7

        return euclidean_weight, bitmap_weight
