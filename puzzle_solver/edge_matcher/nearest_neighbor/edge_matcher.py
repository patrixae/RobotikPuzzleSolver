from typing import Callable
import numpy as np
from puzzle_solver.model import Edge, Puzzle, Point
from ..edge_matcher import EdgeMatcher


class NearestEdgeMatcher(EdgeMatcher):
    puzzle: Puzzle
    distances: dict[Edge, dict[Edge, float]]
    similarities: dict[Edge, dict[Edge, float]]

    def __init__(self, puzzle: Puzzle):
        self.puzzle = puzzle
        self.distances = self.calc_euclidean_edge_distances()
        self.similarities = self.calc_edge_similarities()


    def calc_euclidean_edge_distances(self) -> dict[Edge, dict[Edge, float]]:
        """Calculates the euclidean distance between all points of all viable edges"""
        edges: list[Edge] = self.puzzle.get_edges()
        distances: dict[Edge, dict[Edge, float]] = {}
        for i, edge_from in enumerate(edges):
            for edge_to in edges[i:]:
                # only calc for viable edges e.g. monk <-> nun
                distance = self.calc_euclidean_edge_distance(edge_from, edge_to)
                distances[edge_from][edge_to] = distance
                if edge_to not in distances:
                    distances[edge_to] = {}
                distances[edge_to][edge_from] = distance
        return distances

    def calc_euclidean_edge_distance(self, edge_from: Edge, edge_to: Edge) -> float:
        """Calculates the euclidean distance between all points of a edge"""
        distance: float = 0
        points_from: list[Point] = edge_from.get_points()
        points_to: list[Point] = edge_to.get_points()
        point_count = min(len(points_from), len(points_to))
        if point_count == 0:
            return float('inf')
        
        for k in range(point_count):
            distance += points_from[k].get_length_to(points_to[k])
        
        # Calculate average distance
        avg_distance = distance / point_count
        return avg_distance

    def calc_edge_similarities(self) -> dict[Edge, dict[Edge, float]]:
        """Converts distances to similarity scores using exponential decay"""
        similarities: dict[Edge, dict[Edge, float]] = {}
        
        # Decay factor controls how quickly similarity decreases with distance
        decay_factor = 0.1 # can be changed as needed
        
        for edge_from in self.distances:
            similarities[edge_from] = {}
            for edge_to in self.distances[edge_from]:
                # Convert distance to similarity score (0-1 range)
                distance = self.distances[edge_from][edge_to]
                similarity = np.exp(-decay_factor * distance)
                similarities[edge_from][edge_to] = similarity
                
        return similarities
    
    def match(self, edge: Edge) -> Edge:
        """Return the best match for a given edge based on similarity scores"""
        if edge not in self.similarities:
            return None
            
        match_edges = list(self.similarities[edge].keys())
        if not match_edges:
            return None
            
        # Sort by similarity (highest first)
        sort_similarity_func: Callable[[Edge], float] = lambda x: self.similarities[edge][x]
        matches_sorted: list[Edge] = sorted(match_edges, key=sort_similarity_func, reverse=True)
        
        return matches_sorted[0]
    
    def get_similarity(self, edge_from: Edge, edge_to: Edge) -> float:
        """Return the precomputed similarity score between two edges"""
        if edge_from in self.similarities and edge_to in self.similarities[edge_from]:
            return self.similarities[edge_from][edge_to]
        return 0.0
