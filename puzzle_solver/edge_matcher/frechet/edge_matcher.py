from typing import Tuple, List

from frechetdist import frdist

# pylint: disable=duplicate-code
# pylint: disable=R0401
from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge


class FrechetEdgeMatcher(EdgeMatcher):

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """
        Calculates the discrete Frechet distance between two edges/their points.
        :param edge1: Anchor edge to be matched too.
        :param edge2: Fixation edge to bes matched too.
        :return: float value indicating the similarity between the two edges/their points.
        """
        # pylint: disable=duplicate-code
        edge1.normalize()
        edge2.normalize()
        if edge1.equidistant_edge is None:
            edge1.equidistant_edge = edge1.get_edge_with_point_count(40)
        if edge2.equidistant_edge is None:
            edge2.equidistant_edge = edge2.get_edge_with_point_count(40)
        coords1: List[Tuple[float, float]] = edge1.equidistant_edge.get_edge_coordinates()
        coords2: List[Tuple[float, float]] = edge2.equidistant_edge.get_edge_coordinates()
        distance: float = frdist(coords1, coords2)
        normalized_similarity: float = 1 / (1 + distance)
        return normalized_similarity
