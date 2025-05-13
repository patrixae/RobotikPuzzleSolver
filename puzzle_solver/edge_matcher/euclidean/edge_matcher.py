import numpy as np
from puzzle_solver.model import Edge, Point
from puzzle_solver.model.edge import EdgeType
from ..edge_matcher import EdgeMatcher


class MaxPointDistanceEdgeMatcher(EdgeMatcher):
    def __init__(self, edges=None, decay_factor=0.01):
        if edges is not None:
            self.decay_factor = self.calculate_optimal_decay_factor(edges)
        else:
            self.decay_factor = decay_factor
            
    def calculate_optimal_decay_factor(self, edges, percentile=65):
        distances = []
        
        # Calculate representative distances between potential matching edges
        for edge1 in edges:
            for edge2 in edges:
                # Only consider valid potential matches based on edge types
                if (edge1.type != edge2.type and 
                    edge1.type != EdgeType.OUTER and 
                    edge2.type != EdgeType.OUTER and
                    edge1.type != EdgeType.NON_DET and 
                    edge2.type != EdgeType.NON_DET):
                    
                    # Use the same distance calculation method for consistency
                    max_dist = self.calc_edge_distance(edge1, edge2)
                    
                    # Exclude infinite distances (no points in common)
                    if max_dist != float("inf"):
                        distances.append(max_dist)
        
        if not distances:
            return 0.01  # fallback
        
        # Use a percentile of the distances to determine characteristic distance
        reference_distance = np.percentile(distances, percentile)
        
        # Avoid division by zero
        if reference_distance < 0.001:
            return 1.0  # High decay for extremely close matches
            
        # Set decay factor so that edges at the reference distance have a similarity of 0.5
        # ln(0.5) ≈ -0.693, so similarity will be 0.5 at the reference distance
        decay_factor = 0.693 / reference_distance
        
        # Keep decay factor in reasonable bounds
        return max(0.001, min(1.0, decay_factor))

    def calc_edge_distance(self, edge_from: Edge, edge_to: Edge) -> float:
        """Calculates the euclidean distance between all points of a edge"""
        max_distance: float = 0
        points_from: list[Point] = edge_from.get_points()
        points_to: list[Point] = edge_to.get_points()
        point_count = min(len(points_from), len(points_to))
        if point_count == 0:
            return float("inf")

        for k in range(point_count):
            new_distance: float = 0
            new_distance += points_from[k].get_length_to(points_to[k])
            max_distance = max(max_distance, new_distance)

        # max distance for normalization
        return max_distance

    def calc_edge_similarity(self, edge_from: Edge, edge_to: Edge) -> float:
        """Calculates the similarity of two edges"""
        max_dist = self.calc_edge_distance(edge_from, edge_to)
        similarity: float = np.exp(-self.decay_factor * max_dist)
        return similarity

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """Returns the matching result for the two given edges"""
        # impossible edge matchings result in a 0 matching score
        if edge1.type == edge2.type or edge1.type == EdgeType.OUTER or edge2.type == EdgeType.OUTER:
            return 0
        return self.calc_edge_similarity(edge1, edge2)

    def straight_edge(self) -> Edge:
        raise NotImplementedError

    def __str__(self) -> str:
        return f"MaxPointDistanceEdgeMatcher(decay_factor={self.decay_factor:.6f})"

