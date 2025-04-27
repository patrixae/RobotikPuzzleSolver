from typing import Callable
import numpy as np
from puzzle_solver.model import Edge, Puzzle, Point
from puzzle_solver.model.edge import EdgeType
from ..edge_matcher import EdgeMatcher


class NearestEdgeMatcher(EdgeMatcher):
    # Decay factor controls how quickly similarity decreases with distance
    decay_factor = 0.1  # can be changed as needed

    def calc_edge_distance(self, edge_from: Edge, edge_to: Edge) -> float:
        """Calculates the euclidean distance between all points of a edge"""
        distance: float = 0
        points_from: list[Point] = edge_from.get_points()
        points_to: list[Point] = edge_to.get_points()
        point_count = min(len(points_from), len(points_to))
        if point_count == 0:
            return float("inf")

        for k in range(point_count):
            distance += points_from[k].get_length_to(points_to[k])

        # Calculate average distance
        avg_distance = distance / point_count
        return avg_distance

    def calc_edge_similarity(self, edge_from: Edge, edge_to: Edge) -> float:
        """Calculates the similarity of two edges"""
        distance = self.calc_edge_distance(edge_from, edge_to)
        similarity: float = np.exp(-self.decay_factor * distance)
        return similarity

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """Returns the matching result for the two given edges"""
        # impossible edge matchings result in a 0 matching score
        if edge1.type == edge2.type or edge1.type == EdgeType.OUTER or edge2.type == EdgeType.OUTER:
            return 0
        return self.calc_edge_similarity(edge1, edge2)

    def straight_edge(self) -> Edge:
        raise NotImplementedError
