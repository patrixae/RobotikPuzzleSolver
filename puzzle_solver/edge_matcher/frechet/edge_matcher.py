from frechetdist import frdist

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge
from puzzle_solver.model import Point


class FrechetEdgeMatcher(EdgeMatcher):

    @classmethod
    def match(cls, edge1: Edge, edge2: Edge) -> float:
        """
        Calculates the discrete Frechet distance between two edges/their points.
        :param edge1: Anchor edge to be matched too.
        :param edge2: Fixation edge to be matched too.
        :return: float value indicating the similarity between the two edges/their points.
        """
        rotated_points = [Point(-p.x, -p.y) for p in edge2.get_points()]
        rotated_edge2 = Edge(rotated_points, id_=f"{edge2.id}_rotated")
        rotated_edge2.normalize()

        coords1 = edge1.get_edge_coordinates()
        coords2 = rotated_edge2.get_edge_coordinates()
        distance = frdist(coords1, coords2)
        normalized_similarity = 1 / (1 + distance)
        return normalized_similarity

    def straight_edge(self) -> Edge:
        raise NotImplementedError
