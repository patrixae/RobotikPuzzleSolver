# mypy: disable-error-code="assignment"
from typing import Dict, List, Tuple, Optional, TypedDict
import numpy as np
from numpy.typing import NDArray
from puzzle_solver.model import Edge
from puzzle_solver.model.edge import EdgeType
from ..edge_matcher import EdgeMatcher


class DistanceResult(TypedDict):
    max_distance: float
    mean_distance: float


class EuclideanEdgeMatcher(EdgeMatcher):
    """Edge matcher using point-to-point euclidean distance calculation"""

    # Distance calculation weights
    MAX_WEIGHT = 0.39
    MEAN_WEIGHT = 0.61

    def __init__(self, edges: Optional[List[Edge]] = None) -> None:
        """Initialize the edge matcher"""
        self.edges = edges
        self.array_cache: Dict[str, NDArray[np.float64]] = {}
        self.distance_cache: Dict[str, DistanceResult] = {}

        self._interpolation_point_count: Optional[int] = None
        self._decay_factor: Optional[float] = None

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """
        Compares two edges and returns a similarity score between 0.0 (no match)
        and 1.0 (perfect match)
        """
        return self._calc_similarity_score(edge1, edge2)

    def straight_edge(self) -> Edge:
        raise NotImplementedError("straight_edge() not implemented")

    def _calc_similarity_score(self, edge_from: Edge, edge_to: Edge) -> float:
        """Calculate similarity score between two edges."""
        # Prepare edges for comparison
        male_points, female_points, compatible = self._prepare_edges_for_comparison(
            edge_from, edge_to
        )
        if not compatible:
            return 0.0

        # Calculate point-to-point distances
        result = self._get_distance(male_points, female_points)

        # Combine distance metrics
        combined_distance = (
            self.MAX_WEIGHT * result["max_distance"] + self.MEAN_WEIGHT * result["mean_distance"]
        )

        # Calculate similarity score using exponential decay
        similarity = np.exp(-self.decay_factor * combined_distance)
        return similarity

    def _calc_decay_factor(self, edges: List[Edge]) -> float:
        """Calculate optimal decay factor based on edge samples."""
        male_edges = [e for e in edges if e.type == EdgeType.MALE]
        female_edges = [e for e in edges if e.type == EdgeType.FEMALE]

        if not male_edges or not female_edges:
            return 1.0

        distances = []
        # Sample edge pairs for efficiency
        for male in male_edges[:70]:
            for female in female_edges[:70]:
                male_pts, female_pts, compatible = self._prepare_edges_for_comparison(male, female)
                if compatible:
                    result = self._get_distance(male_pts, female_pts)
                    distances.append(result["mean_distance"])

        if not distances:
            return 1.0

        try:
            reference_distance = max(float(np.median(distances)), 0.1)
            return 0.5 / reference_distance
        except (ValueError, TypeError):
            return 1.0

    def _get_distance(
        self,
        points1: NDArray[np.float64],
        points2: NDArray[np.float64],
    ) -> DistanceResult:
        """Calculate or retrieve cached distances between point arrays"""
        cache_key = self._create_cache_key(points1, points2)

        if cache_key not in self.distance_cache:
            # Calculate point-to-point distances
            distances = np.sqrt(np.sum((points1 - points2) ** 2, axis=1))

            # Calculate and cache all metrics
            self.distance_cache[cache_key] = {
                "max_distance": float(np.max(distances)),
                "mean_distance": float(np.mean(distances)),
            }

        return self.distance_cache[cache_key]

    def _get_edge_array(self, edge: Edge) -> NDArray[np.float64]:
        """Get or create cached array for an edge"""
        if edge.id not in self.array_cache:
            # Cache miss - create interpolated edge and cache it
            interp_edge = edge.get_edge_with_point_count(self.interpolation_point_count)
            self.array_cache[edge.id] = interp_edge.ndarray_points

        return self.array_cache[edge.id]

    def _prepare_edges_for_comparison(self, edge1: Edge, edge2: Edge) -> Tuple[
        NDArray[np.float64],
        NDArray[np.float64],
        bool,
    ]:
        """Prepare edges for comparison, ensuring correct male/female pairing"""
        if edge1.type == EdgeType.MALE and edge2.type == EdgeType.FEMALE:
            male_edge, female_edge = edge1, edge2
        elif edge2.type == EdgeType.MALE and edge1.type == EdgeType.FEMALE:
            male_edge, female_edge = edge2, edge1
        else:
            # Incompatible edge types
            return np.array([]), np.array([]), False

        male_points = self._get_edge_array(male_edge)
        female_points = self._get_edge_array(female_edge)
        return male_points, female_points, True

    @staticmethod
    def _create_cache_key(points1: NDArray[np.float64], points2: NDArray[np.float64]) -> str:
        """Create a cache key using array content hash"""
        hash1 = hash(points1.tobytes())
        hash2 = hash(points2.tobytes())
        return f"{hash1}_{hash2}"

    @property
    def interpolation_point_count(self) -> int:
        """Get interpolation point count"""
        if self._interpolation_point_count is None:
            if self.edges is not None:
                self._interpolation_point_count = Edge.get_interpolating_point_count(self.edges)
                print(f"interpolation point count: {self._interpolation_point_count}")
            else:
                self._interpolation_point_count = 30
        return self._interpolation_point_count

    @property
    def decay_factor(self) -> float:
        """Get decay factor"""
        if self._decay_factor is None:
            if self.edges is not None:
                self._decay_factor = self._calc_decay_factor(self.edges)
                for edge in self.edges:
                    self._get_edge_array(edge)
            else:
                self._decay_factor = 0.5
        return self._decay_factor
