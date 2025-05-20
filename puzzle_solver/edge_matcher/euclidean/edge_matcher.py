import math
import numpy as np
from typing import Dict, List, Tuple, Optional, Any, Union
from puzzle_solver.model import Edge
from puzzle_solver.model.edge import EdgeType
from ..edge_matcher import EdgeMatcher


class MaxPointDistanceEdgeMatcher(EdgeMatcher):
    def __init__(self, edges: Optional[List[Edge]] = None) -> None:
        self.edge_cache: Dict[str, Edge] = {}
        self.array_cache: Dict[str, np.ndarray] = {}
        self.distance_cache: Dict[Tuple[int, int], Dict[str, Any]] = {}

        if edges is not None:
            self.interpolation_point_count = Edge.get_interpolating_point_count(edges)
            self.decay_factor = self.calculate_optimal_decay_factor(edges)

            # Cache edge data
            for edge in edges:
                self._get_edge_array(edge)
        else:
            self.interpolation_point_count = 30
            self.decay_factor = 0.5  # Default decay factor

    def _get_distance(self, points1: np.ndarray, points2: np.ndarray) -> Dict[str, Any]:
        """Calculate or retrieve cached distances between point arrays"""
        # unique cache key
        cache_key = (id(points1), id(points2))

        if cache_key not in self.distance_cache:
            # For each point in points1, find the minimum distance to any point in points2
            distances = np.zeros(len(points1))
            closest_indices = np.zeros(len(points1), dtype=int)  # Add this line

            for i, p1 in enumerate(points1):
                # Calculate distances with higher weight for y-component
                dx = p1[0] - points2[:, 0]
                dy = p1[1] - points2[:, 1]
                # Weight y-component 5x more to favor vertical connections
                weighted_distances = np.sqrt(dx**2 + (5.0 * dy) ** 2)
                closest_idx = np.argmin(weighted_distances)

                # Store actual Euclidean distance
                distances[i] = np.sqrt(
                    (p1[0] - points2[closest_idx, 0]) ** 2 + (p1[1] - points2[closest_idx, 1]) ** 2
                )
                closest_indices[i] = closest_idx

            max_distance = np.max(distances)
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
            return 5.0  # Default strong decay

        distances = []
        # Calculate distances between first 5 male/female pairs
        for male in male_edges[:5]:
            for female in female_edges[:5]:
                male_pts, female_pts, compatible = self._prepare_edges_for_comparison(male, female)
                if compatible and male_pts is not None and female_pts is not None:
                    # Calculate max distance between corresponding points
                    dist = self._get_distance(male_pts, female_pts)["max_distance"]
                    distances.append(dist)

        if not distances:
            return 5.0

        try:
            reference_distance = np.median(distances)
            # Add minimum distance threshold to prevent decay factor collapse
            reference_distance = max(reference_distance, 0.1)
            decay = math.log(2) / (0.5 * reference_distance)
            # Constrain decay factor
            return min(max(decay, 0.5), 10.0)
        except:
            return 5.0

    def calc_similarity_score(self, edge_from: Edge, edge_to: Edge) -> float:
        """Improved similarity calculation with outlier rejection"""
        # Prepare edges for comparison
        male_points, female_flipped, compatible = self._prepare_edges_for_comparison(
            edge_from, edge_to
        )
        self._last_comparison = None
        if not compatible:
            print("Incompatible edges")
            return 0.0

        self._last_comparison = {
            "male_points": male_points,
            "female_points": female_flipped,
            "distances": None,
            "max_distance": None,
            "mean_distance": None,
        }

        # Calculate point-to-point distances
        result = self._get_distance(male_points, female_flipped)
        distances = result["distances"]
        closest_indices = result["closest_indices"]

        max_distance = np.max(distances)
        mean_distance = np.mean(distances)

        self._last_comparison.update(
            {
                "distances": distances,
                "max_distance": max_distance,
                "mean_distance": mean_distance,
                "closest_indices": closest_indices,
            }
        )

        # Weighted distance score with higher emphasis on max distance
        combined_distance = 0.6 * max_distance + 0.4 * mean_distance

        # Increase decay factor for sharper differentiation
        effective_decay = self.decay_factor * 2.0  # Double the decay effect

        # Calculate similarity score
        similarity = np.exp(-effective_decay * combined_distance)

        return similarity

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """Returns the matching result for the two given edges"""
        similarity = self.calc_similarity_score(edge1, edge2)
        comparison_data = getattr(self, "_last_comparison", None)
        self._last_match_data = comparison_data
        return similarity
    
    def match_with_data(self, edge1: Edge, edge2: Edge) -> tuple[float, Optional[Dict[str, Any]]]:
        """Version of match that returns both similarity and comparison data"""
        similarity = self.match(edge1, edge2)
        return similarity, self._last_match_data
    
    def _prepare_edges_for_comparison(
        self, edge1: Edge, edge2: Edge
    ) -> Tuple[Optional[np.ndarray], Optional[np.ndarray], bool]:
        if edge1.type == EdgeType.MALE and edge2.type == EdgeType.FEMALE:
            male_edge, female_edge = edge1, edge2
        elif edge2.type == EdgeType.MALE and edge1.type == EdgeType.FEMALE:
            male_edge, female_edge = edge2, edge1
        else:
            return None, None, False

        # Get the male edge points as is
        male_points_raw = self._get_edge_array(male_edge)

        # Flip the female edge to align with male
        female_points_raw = np.flipud(self._get_edge_array(female_edge))

        # Normalize both edges (this ensures upward bulges)
        male_points, male_max_x = self._normalize_for_matching(male_points_raw)
        female_points, female_max_x = self._normalize_for_matching(female_points_raw)

        # Rescale female to male's scale
        scale_factor = female_max_x / male_max_x
        #female_points_rescaled = female_points * scale_factor

        # Align starting points
        #translation = male_points[0] - female_points_rescaled[0]
        #female_points_aligned = female_points_rescaled + translation

        return male_points, female_points, True

    def _normalize_for_matching(self, points: np.ndarray) -> Tuple[np.ndarray, float]:
        """Normalize edge for comparison with rotation and proportional scaling"""
        if len(points) < 2:
            return points, 1.0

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

        # Scale X-axis to [0,1] based on the maximum X-value
        max_x = np.max(rotated[:, 0])
        if max_x < 1e-6:  # Avoid division by zero
            max_x = 1e-6
        scaled = rotated / max_x 

        # Ensure upward bulge
        middle_idx = len(scaled) // 2
        avg_y = np.mean(scaled[middle_idx - 2 : middle_idx + 2, 1])
        if avg_y < 0:
            scaled[:, 1] *= -1  # Flip Y-axis
        return scaled, max_x

    def _get_edge_array(self, edge: Edge) -> np.ndarray:
        """Get or create array for an edge"""
        # Create a unique cache key using the full edge ID
        if edge.id not in self.array_cache:
            # Cache miss - create interpolated edge and cache it
            interp_edge = edge.get_edge_with_point_count(self.interpolation_point_count)
            self.edge_cache[edge.id] = interp_edge

            # Use ndarray_points cached property directly
            self.array_cache[edge.id] = interp_edge.ndarray_points

        return self.array_cache[edge.id]

    def straight_edge(self) -> Edge:
        raise NotImplementedError

    def __str__(self) -> str:
        return f"MaxPointDistanceEdgeMatcher(decay_factor={self.decay_factor:.6f})"
