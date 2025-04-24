from frechetdist import frdist

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge


class FrechetEdgeMatcher(EdgeMatcher):

    @classmethod
    def match(cls, edge1: Edge, edge2: Edge) -> float:
        """
        Calculates the discrete Frechet distance between two edges/their points.
        :param edge1: Anchor edge to be matched too.
        :param edge2: Fixation edge to be matched too.
        :return: float value indicating the similarity between the two edges/their points.
        """
        cnt1 = cls.get_point_coordinates_for(edge=edge1)
        cnt2 = cls.get_point_coordinates_for(edge=edge2)
        distance = frdist(cnt1, cnt2)
        return distance

    def straight_edge(self) -> Edge:
        raise NotImplementedError
