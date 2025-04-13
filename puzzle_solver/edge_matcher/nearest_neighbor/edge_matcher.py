from typing import Callable
import numpy as np
from puzzle_solver.model import Edge, Puzzle, Point
from ..edge_matcher import EdgeMatcher


class NearestEdgeMatcher(EdgeMatcher):
    puzzle: Puzzle
    distances: dict[Edge, dict[Edge, float]]

    def __init__(self, puzzle: Puzzle):
        self.puzzle = puzzle
        self.distances = self.calc_euclidean_edge_distances()

    def calc_euclidean_edge_distances(self) -> dict[Edge, dict[Edge, float]]:
        """Calculates the euclidean distance between all points of all viable edges"""
        edges: list[Edge] = self.puzzle.get_edges()
        distances: dict[Edge, dict[Edge, float]] = {}
        for i, edge_from in enumerate(edges):
            for edge_to in edges[i:]:
                # only calc for viable edges e.g. monk <-> nun
                distances[edge_from][edge_to] = distances[edge_to][
                    edge_from
                ] = self.calc_euclidean_edge_distance(edge_from, edge_to)
        return distances

    def calc_euclidean_edge_distance(self, edge_from: Edge, edge_to: Edge) -> float:
        """Calculates the euclidean distance between all points of a edge"""
        distance: float = 0
        points_from: list[Point] = edge_from.get_points()
        points_to: list[Point] = edge_to.get_points()
        for k in range(len(points_from)):
            distance += points_from[k].get_length_to(points_to[k])
        return distance

    def match(self, edge: Edge) -> Edge:
        """Return the best match for a given edge"""
        match_edges: list[Edge] = list(self.distances[edge])
        sort_dist_func: Callable[[Edge], float] = lambda x: self.distances[edge][x]
        matches_sorted: list[Edge] = sorted(match_edges, key=sort_dist_func)
        return matches_sorted[0]
