import math

# pylint: disable=R0401
from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge
from puzzle_solver.model import EdgeType
from .match_function import MatchFunction, ExponentialMatchFunction


class EdgeDistanceEdgeMatcher(EdgeMatcher):
    distance_diff = 0.0

    def __init__(self, edges: list[Edge]):
        self.compute_distance_diff(edges)
        self.match_function: MatchFunction = ExponentialMatchFunction()
        self.counter = 0

    def match(self, edge1: Edge, edge2: Edge) -> float:
        if edge1.type is edge2.type:
            return 0
        if edge1.type is EdgeType.OUTER or edge2.type is EdgeType.OUTER:
            return 0
        if edge1.id == edge2.id:
            return 0
        distance_1 = self.calculate_distance(edge1)
        distance_2 = self.calculate_distance(edge2)
        if edge1.id == "puz_3_edge_1":
            print(abs(distance_2 - distance_1))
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
        print(longest_distance)
        print(shortest_distance)
        print(self.distance_diff)

    def calculate_distance(self, edge: Edge) -> float:
        vertices = edge.vertices
        distance = 0.0
        if self.vertices and len(self.vertices) == 2:
            distance = math.sqrt(
                (vertices[0].y - vertices[1].y) ** 2 + (vertices[0].x - vertices[1].x) ** 2
            )
        return distance

    def straight_edge(self) -> Edge:
        raise NotImplementedError
