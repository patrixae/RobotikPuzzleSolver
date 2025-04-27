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
        coords1 = edge1.get_edge_coordinates()
        coords2 = edge2.get_edge_coordinates()
        rotated_coords2 = [(-x, -y) for (x, y) in coords2]
        distance = frdist(coords1, rotated_coords2)
        return distance

    def straight_edge(self) -> Edge:
        raise NotImplementedError
