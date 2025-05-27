import math
import numpy as np
from typing import Dict, List, Tuple, Optional, TypedDict, cast
from puzzle_solver.model import Edge
from puzzle_solver.model.edge import EdgeType
from ..edge_matcher import EdgeMatcher

class DistanceResult(TypedDict):
    distances: np.ndarray
    max_distance: float
    closest_indices: np.ndarray

class MaxPointDistanceEdgeMatcher(EdgeMatcher):
    def __init__(self, edges: Optional[List[Edge]] = None) -> None:
        self.array_cache: Dict[str, np.ndarray[Tuple[int, int], np.dtype[np.float64]]] = {}
        self.distance_cache: Dict[str, DistanceResult] = {} 
        self._last_comparison = None 
        self._last_match_data = None 

        if edges is not None:
            self.interpolation_point_count = Edge.get_interpolating_point_count(edges)
            self.decay_factor = self.calculate_optimal_decay_factor(edges)

            # Cache edge data
            for edge in edges:
                self._get_edge_array(edge)
        else:
            self.interpolation_point_count = 30
            self.decay_factor = 0.5  # Default decay factor

    def _create_cache_key(self, points1: np.ndarray, points2: np.ndarray) -> str:
        """Create a stable cache key using array content hash"""
        hash1 = hash(points1.tobytes())
        hash2 = hash(points2.tobytes())
        return f"{hash1}_{hash2}"

    def _get_distance(self, points1: np.ndarray[Tuple[int, int], np.dtype[np.float64]], 
                     points2: np.ndarray[Tuple[int, int], np.dtype[np.float64]]) -> DistanceResult:
        """Calculate or retrieve cached distances between point arrays"""
        # unique cache key
        cache_key = self._create_cache_key(points1, points2)

        if cache_key not in self.distance_cache:
            # For each point in points1, find the minimum Euclidean distance to any point in points2
            distances = np.zeros(len(points1))
            closest_indices = np.zeros(len(points1), dtype=int)

            for i, p1 in enumerate(points1):
                euclidean_distances = np.sqrt(
                    (p1[0] - points2[:, 0]) ** 2 + (p1[1] - points2[:, 1]) ** 2
                )
                closest_idx = np.argmin(euclidean_distances)
                distances[i] = euclidean_distances[closest_idx]
                closest_indices[i] = closest_idx
            max_distance = float(np.max(distances))
            self.distance_cache[cache_key] = {
                "distances": distances,
                "max_distance": max_distance,
                "closest_indices": closest_indices,
            }

        return self.distance_cache[cache_key]

    def calc_edge_distance(self, edge_from: Edge, edge_to: Edge) -> float:
        """Calculates the euclidean distance between edges using cached numpy arrays"""
        from_array = self._get_edge_array(edge_from)
        to_array = self._get_edge_array(edge_to)

        point_count = min(len(from_array), len(to_array))
        if point_count == 0:
            return float("inf")

        result = self._get_distance(from_array[:point_count], to_array[:point_count])
        return result["max_distance"]

    def calculate_optimal_decay_factor(self, edges: List[Edge]) -> float:
        """Calculate decay factor with safeguards"""
        male_edges = [e for e in edges if e.type == EdgeType.MALE]
        female_edges = [e for e in edges if e.type == EdgeType.FEMALE]

        if not male_edges or not female_edges:
            return 1.0

        distances = []
        # Calculate distances between first 5 male/female pairs
        for male in male_edges[:10]:
            for female in female_edges[:10]:
                male_pts, female_pts, compatible = self._prepare_edges_for_comparison(male, female)
                if compatible:
                    result = self._get_distance(male_pts, female_pts)
                    mean_dist = np.mean(result["distances"])
                    distances.append(mean_dist)

        if not distances:
            return 1.0

        try:
            reference_distance = max(np.median(distances),0.1)
            decay = 0.5 / reference_distance
            # Constrain decay factor
            return min(max(decay, 0.1), 5.0)
        except:
            return 1.0

    def calc_similarity_score(self, edge_from: Edge, edge_to: Edge) -> float:
        """Improved similarity calculation with outlier rejection"""
        # Prepare edges for comparison
        male_points, female_flipped, compatible = self._prepare_edges_for_comparison(
            edge_from, edge_to
        )
        if not compatible:
            return 0.0

        self._last_comparison = {
            "male_points": male_points,
            "female_points": female_flipped,
            "distances": None,
            "max_distance": None,
            "mean_distance": None,
            "closest_indices": None,
        }

        # Calculate point-to-point distances
        result = self._get_distance(male_points, female_flipped)
        distances = result["distances"]
        closest_indices = result["closest_indices"]

        max_distance = np.max(distances)
        mean_distance = np.mean(distances)
        median_distance = np.median(distances) 

        self._last_comparison.update(
            {
                "distances": distances,
                "max_distance": max_distance,
                "mean_distance": mean_distance,
                "closest_indices": closest_indices,
            }
        )

        combined_distance = 0.2 * max_distance + 0.5 * mean_distance + 0.3 * median_distance

        effective_decay = self.decay_factor

        # Calculate similarity score
        similarity = np.exp(-effective_decay * combined_distance)
        
        return similarity

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """Returns the matching result for the two given edges"""
        similarity = self.calc_similarity_score(edge1, edge2)
        comparison_data = getattr(self, "_last_comparison", None)
        self._last_match_data = comparison_data
        return similarity
    
    def match_with_data(self, edge1: Edge, edge2: Edge) -> tuple[float, Optional[Dict]]:
        """Version of match that returns both similarity and comparison data"""
        similarity = self.match(edge1, edge2)
        return similarity, self._last_match_data
    
    def _prepare_edges_for_comparison(
        self, edge1: Edge, edge2: Edge
    ) -> Tuple[Optional[np.ndarray[Tuple[int, int], np.dtype[np.float64]]], 
               Optional[np.ndarray[Tuple[int, int], np.dtype[np.float64]]], bool]:
        if edge1.type == EdgeType.MALE and edge2.type == EdgeType.FEMALE:
            male_edge, female_edge = edge1, edge2
        elif edge2.type == EdgeType.MALE and edge1.type == EdgeType.FEMALE:
            male_edge, female_edge = edge2, edge1
        else:
            return None, None, False
        male_points_raw = self._get_edge_array(male_edge)
        female_points_raw = self._get_edge_array(female_edge)
        
        female_flipped = np.flipud(female_points_raw)

        male_points = self._normalize_for_matching(male_points_raw)
        female_normal = self._normalize_for_matching(female_points_raw)
        female_flipped_norm = self._normalize_for_matching(female_flipped)
        
        # Test both orientations and pick the better one
        result_normal = self._get_distance(male_points, female_normal)
        result_flipped = self._get_distance(male_points, female_flipped_norm)
        
        mean_normal = np.mean(result_normal["distances"])
        mean_flipped = np.mean(result_flipped["distances"])
        
        if mean_normal < mean_flipped:
            female_points = female_normal
        else:
            female_points = female_flipped_norm


        return male_points, female_points, True

    def _normalize_for_matching(self, points: np.ndarray[Tuple[int, int], np.dtype[np.float64]]
    ) -> np.ndarray[Tuple[int, int], np.dtype[np.float64]]:
        """Normalize edge for comparison with rotation"""
        if len(points) < 2:
            return points

        # Convert to numpy array
        points = np.array(points)

        # Translate to origin
        translated = points - points[0]

        # Rotate to horizontal axis
        dx = translated[-1, 0]
        dy = translated[-1, 1]
        angle = np.arctan2(dy, dx)
        rotation_matrix = np.array(
            [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
        )
        rotated = translated @ rotation_matrix

        normalized = cast(np.ndarray[Tuple[int, int], np.dtype[np.float64]], rotated)
        # Ensure upward bulge
        middle_idx = len(normalized) // 2
        avg_y = np.mean(normalized[middle_idx - 2 : middle_idx + 2, 1])
        if avg_y < 0:
            normalized[:, 1] *= -1  # Flip Y-axis
        return normalized

    def _get_edge_array(self, edge: Edge) -> np.ndarray[Tuple[int, int], np.dtype[np.float64]]:
        """Get or create array for an edge"""
        # Create a unique cache key using the full edge ID
        if edge.id not in self.array_cache:
            # Cache miss - create interpolated edge and cache it
            interp_edge = edge.get_edge_with_point_count(self.interpolation_point_count)
            # Use ndarray_points cached property directly
            self.array_cache[edge.id] = interp_edge.ndarray_points

        return self.array_cache[edge.id]

    def straight_edge(self) -> Edge:
        raise NotImplementedError

    def __str__(self) -> str:
        return f"MaxPointDistanceEdgeMatcher(decay_factor={self.decay_factor:.6f})"