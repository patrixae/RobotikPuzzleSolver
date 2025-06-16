# mypy: disable-error-code="assignment"
import itertools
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
    DEFAULT_MAX_WEIGHT = 0.39
    DEFAULT_MEAN_WEIGHT = 0.61

    def __init__(self, edges: Optional[List[Edge]] = None, adaptive_weights: bool = True) -> None:
        """Initialize the edge matcher"""
        self.edges = edges
        self.adaptive_weights = adaptive_weights
        self.array_cache: Dict[str, NDArray[np.float64]] = {}
        self.distance_cache: Dict[str, DistanceResult] = {}

        self._interpolation_point_count: Optional[int] = None
        self._decay_factor: Optional[float] = None
        self._max_weight: Optional[float] = None
        self._mean_weight: Optional[float] = None
        self._sampling_result: Optional[List[DistanceResult]] = None

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """
        Compares two edges and returns a similarity score between 0.0 (no match)
        and 1.0 (perfect match)
        """
        return self._calc_similarity_score(edge1, edge2)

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
            self.max_weight * result["max_distance"] + self.mean_weight * result["mean_distance"]
        )

        # Calculate similarity score using exponential decay
        similarity = np.exp(-self.decay_factor * combined_distance)
        return similarity

    def _get_sampling_data(self) -> List[DistanceResult]:
        """Perform edge sampling once and cache the results for reuse."""
        if self._sampling_result is not None:
            return self._sampling_result

        if not self.edges:
            self._sampling_result = []
            return self._sampling_result

        male_edges = [e for e in self.edges if e.type == EdgeType.MALE]
        female_edges = [e for e in self.edges if e.type == EdgeType.FEMALE]

        if not male_edges or not female_edges:
            self._sampling_result = []
            return self._sampling_result

        distance_results = []

        # Single sampling loop used by both adaptive weights and decay factor
        edge_pairs = itertools.product(male_edges[:50], female_edges[:50])
        for male, female in edge_pairs:
            male_pts, female_pts, compatible = self._prepare_edges_for_comparison(male, female)
            if compatible:
                result = self._get_distance(male_pts, female_pts)
                distance_results.append(result)

        self._sampling_result = distance_results
        return self._sampling_result

    def _calc_adaptive_weights(self) -> Tuple[float, float]:
        """Calculate adaptive weights using simplified scale-normalized approach."""
        sampling_data = self._get_sampling_data()
        max_distances = [result["max_distance"] for result in sampling_data]
        mean_distances = [result["mean_distance"] for result in sampling_data]

        # Calculate standard deviations
        max_std = np.std(max_distances)
        mean_std = np.std(mean_distances)

        # Avoid division by zero
        if max_std < 1e-6 or mean_std < 1e-6:
            return self.DEFAULT_MAX_WEIGHT, self.DEFAULT_MEAN_WEIGHT

        # Lower std gets higher weight
        max_weight = mean_std / (max_std + mean_std)
        mean_weight = max_std / (max_std + mean_std)

        print(f"adaptive weights - max: {max_weight:.3f}, mean: {mean_weight:.3f}")
        print(f"max_std: {max_std:.3f}, mean_std: {mean_std:.3f}")
        print(
            f"weight change from defaults: max {max_weight - self.DEFAULT_MAX_WEIGHT:+.3f}, mean {mean_weight - self.DEFAULT_MEAN_WEIGHT:+.3f}"
        )

        return float(max_weight), float(mean_weight)

    def _calc_decay_factor(self) -> float:
        """Calculate optimal decay factor based on edge samples."""
        sampling_data = self._get_sampling_data()
        mean_distances = [result["mean_distance"] for result in sampling_data]

        if not mean_distances:
            return 1.0

        try:
            reference_distance = max(float(np.median(mean_distances)), 0.1)
            return 0.5 / reference_distance
        except (ValueError, TypeError):
            return 1.0

    def _ensure_weights_calculated(self) -> None:
        """Ensure both weights are calculated together in a single call."""
        if self._max_weight is None or self._mean_weight is None:
            if self.adaptive_weights and self.edges is not None:
                self._max_weight, self._mean_weight = self._calc_adaptive_weights()
            else:
                self._max_weight = self.DEFAULT_MAX_WEIGHT
                self._mean_weight = self.DEFAULT_MEAN_WEIGHT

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
                self._decay_factor = self._calc_decay_factor()
                for edge in self.edges:
                    self._get_edge_array(edge)
            else:
                self._decay_factor = 0.5
        return self._decay_factor

    @property
    def max_weight(self) -> float:
        """Get max weight (adaptive or default)"""
        self._ensure_weights_calculated()
        assert self._max_weight is not None
        return self._max_weight

    @property
    def mean_weight(self) -> float:
        """Get mean weight (adaptive or default)"""
        self._ensure_weights_calculated()
        assert self._mean_weight is not None
        return self._mean_weight
