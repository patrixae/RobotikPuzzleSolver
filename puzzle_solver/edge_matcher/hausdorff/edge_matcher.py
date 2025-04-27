import cv2
import numpy as np

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge


class HausdorffEdgeMatcher(EdgeMatcher):
    hausdorff_distance_extractor: cv2.HausdorffDistanceExtractor = cv2.createHausdorffDistanceExtractor()

    @classmethod
    def match(cls, edge1: Edge, edge2: Edge) -> float:
        """
        Uses the Hausdorff distance extractor to find the hausdorff distance between two edges/their points.
        :param edge1: Anchor edge to be matched too.
        :param edge2: Fixation edge to be matched too.
        :return: float value indicating the similarity between the two edges/their points.
        """
        anchor_points = np.array(edge1.get_edge_coordinates(), dtype=np.float32).reshape(-1, 1, 2)
        edge2_coords = edge2.get_edge_coordinates()
        rotated_coords = [(-x, -y) for (x, y) in reversed(edge2_coords)]
        fixture_points = np.array(rotated_coords, dtype=np.float32).reshape(-1, 1, 2)
        distance = cls.hausdorff_distance_extractor.computeDistance(anchor_points, fixture_points)
        return distance

    def straight_edge(self) -> Edge:
        raise NotImplementedError
