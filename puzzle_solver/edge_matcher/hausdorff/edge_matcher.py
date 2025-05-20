import cv2
import numpy as np

# pylint: disable=R0401
# pylint: disable=no-member
from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge
from puzzle_solver.model.puzzle import Puzzle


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
        edge1.normalize()
        edge2.normalize()
        anchor_points = np.array(  # pylint: disable=E1121
            edge1.get_edge_coordinates(), dtype=np.float32
        ).reshape(-1, 1, 2)
        fixture_points = np.array(  # pylint: disable=E1121
            edge2.get_edge_coordinates(), dtype=np.float32
        ).reshape(-1, 1, 2)
        distance: float = self.hausdorff_distance_extractor.computeDistance(
            anchor_points, fixture_points
        )
        return distance

    def straight_edge(self) -> Edge:
        raise NotImplementedError

    def setup(self, puzzle: Puzzle) -> None:
        pass
