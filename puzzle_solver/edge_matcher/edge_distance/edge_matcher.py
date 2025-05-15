import math

# pylint: disable=R0401
from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge
from .match_function import MatchFunction, ExponentialMatchFunction

class EdgeDistanceEdgeMatcher(EdgeMatcher):
    distance_diff = 0.0
    match_function = 2

    def __init__(self, edges: list[Edge]):
        self.compute_distance_diff(edges)
        self.match_function = ExponentialMatchFunction()

    def match(self, edge1: Edge, edge2: Edge) -> float:
        distance_1 = self.calculate_distance(edge1)
        distance_2 = self.calculate_distance(edge2)
        return self.match_function.calculate_match(distance_1, distance_2, self.distance_diff)

    def set_match_function(self, match_function: MatchFunction) -> None:
        self.match_function = match_function

    def compute_distance_diff(self, edges: list[Edge]) -> None:
        longest_distance = 0.0
        shortest_distance = float("inf")

        for edge in edges:
            distance = self.calculate_distance(edge)
            longest_distance = max(longest_distance, distance)
            shortest_distance = min(shortest_distance, distance)

        self.distance_diff = abs(longest_distance - shortest_distance)

    def calculate_distance(self, edge: Edge) -> float:
        point_0 = edge.points[0]
        point_1 = edge.points[-1]
        distance = math.sqrt((point_0.y - point_1.y) ** 2 + (point_0.x - point_1.x) ** 2)
        return distance

    def straight_edge(self) -> Edge:
        raise NotImplementedError
