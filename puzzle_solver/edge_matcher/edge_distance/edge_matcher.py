import math

# pylint: disable=R0401
from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge, EdgeType
from .match_function import MatchFunction, ExponentialMatchFunction

class EdgeDistanceEdgeMatcher(EdgeMatcher):
    distance_diff = 0.0
    match_function = 2

    def __init__(self, edges: list[Edge]):
        self.compute_distance_diff(edges)
        self.match_function = ExponentialMatchFunction()

    def match(self, edge1: Edge, edge2: Edge) -> float:
        if edge1.type == edge2.type or edge1.type is EdgeType.OUTER or edge2.type is EdgeType.OUTER:
            return 0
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
        start = edge.get_edge_vertices()[0]
        end = edge.get_edge_vertices()[1]
        distance = math.sqrt((start.y - end.y) ** 2 + (start.x - end.x) ** 2)
        return distance

    def straight_edge(self) -> Edge:
        raise NotImplementedError
