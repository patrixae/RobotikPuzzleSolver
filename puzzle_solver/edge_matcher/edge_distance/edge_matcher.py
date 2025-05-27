import math

# pylint: disable=R0401
from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.model.puzzle import Puzzle


class EdgeDistanceEdgeMatcher(EdgeMatcher):
    distance_diff = 0.0
    match_function = 2

    def __init__(self, puzzle: Puzzle) -> None:
        self.compute_distance_diff(puzzle.get_edges())

    def match(self, edge1: Edge, edge2: Edge) -> float:
        distance_1 = self.calculate_distance(edge1)
        distance_2 = self.calculate_distance(edge2)
        edge_match = 0.0

        if EdgeType.OUTER in (edge2.type, edge1.type):
            return 0

        if edge1.type == edge2.type:
            return 0

        match self.match_function:
            case 0:
                edge_match = self.linear_match_function(distance_1, distance_2)
            case 1:
                edge_match = self.quadratic_match_function(distance_1, distance_2)
            case 2:
                edge_match = self.exponential_match_function(distance_1, distance_2)
            case _:
                edge_match = 0
        return edge_match

    def linear_match_function(self, distance_1: float, distance_2: float) -> float:
        return (self.distance_diff - abs(distance_1 - distance_2)) / self.distance_diff

    def quadratic_match_function(self, distance_1: float, distance_2: float) -> float:
        expression = math.pow((abs(distance_1 - distance_2) - self.distance_diff), 2)
        correction_factor = math.pow(1.0 / self.distance_diff, 2)
        return correction_factor * expression

    def exponential_match_function(self, distance_1: float, distance_2: float) -> float:
        gradient = 0.5
        zeros_component = math.exp(-1 * gradient * self.distance_diff)
        distance_component = math.exp(-1 * gradient * abs(distance_1 - distance_2))
        return (distance_component - zeros_component) / (1 - zeros_component)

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
