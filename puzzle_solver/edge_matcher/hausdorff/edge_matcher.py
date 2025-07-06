import cv2
import numpy as np

# pylint: disable=R0401
# pylint: disable=no-member
# pylint: disable=duplicate-code

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge


class HausdorffEdgeMatcher(EdgeMatcher):
    def __init__(self) -> None:
        self.hausdorff_distance_extractor: cv2.HausdorffDistanceExtractor = (  # type: ignore
            cv2.createHausdorffDistanceExtractor()  # type: ignore
        )

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """
        Uses the Hausdorff distance extractor to find the hausdorff distance
        between two edges/their points.
        :param edge1: Anchor edge to be matched too.
        :param edge2: Fixation edge to be matched too.
        :return: float value indicating the similarity between the two edges/their points.
        """
        # pylint: disable=duplicate-code
        edge1.normalize()
        edge2.normalize()
        if edge1.equidistant_edge is None:
            edge1.equidistant_edge = edge1.get_edge_with_point_count(40)
        if edge2.equidistant_edge is None:
            edge2.equidistant_edge = edge2.get_edge_with_point_count(40)
        anchor_points = np.array(  # pylint: disable=E1121
            edge1.equidistant_edge.get_edge_coordinates(), dtype=np.float32
        ).reshape(-1, 1, 2)
        fixture_points = np.array(  # pylint: disable=E1121
            edge2.equidistant_edge.get_edge_coordinates(), dtype=np.float32
        ).reshape(-1, 1, 2)
        distance: float = self.hausdorff_distance_extractor.computeDistance(
            anchor_points, fixture_points
        )
        return 1 / (1 + distance)
