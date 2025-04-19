import cv2
from typing import List, Tuple, Callable
import numpy as np
from numpy._typing import NDArray
import matplotlib.pyplot as plt

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge, Puzzle
from puzzle_solver.edge_matcher.edge_match_matrix import EdgeMatchMatrix


class BitmapEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle: Puzzle = puzzle
        self.sorted_edges = self._sort_edges(edges=self.puzzle.get_edges())
        self.sorted_edge_ids: List[str] = [edge.id for edge in self.sorted_edges]
        self.hd: cv2.HausdorffDistanceExtractor = cv2.createHausdorffDistanceExtractor()
        self.edgeMatchMatrix: EdgeMatchMatrix = self.match_all_edges()

    @staticmethod
    def _sort_edges(edges: List[Edge]) -> List[Edge]:
        key_fn: Callable[[Edge], str] = lambda edge: edge.id
        return sorted(edges, key=key_fn)

    @staticmethod
    def _get_points_as_tuple_list(edge: Edge) -> List[Tuple[float, float]]:
        edge_points = edge.get_points()
        return [(point.x, point.y) for point in edge_points]

    def visualise_edge_match(self, edge1: Edge, edge2: Edge) -> None:
        # Assuming _get_points_as_tuple_list returns a list of tuples like [(float, float), ...]
        points1_np: NDArray[np.float32] = np.array(
            self._get_points_as_tuple_list(edge=edge1), dtype=np.float32
        )
        points2_np: NDArray[np.float32] = np.array(
            self._get_points_as_tuple_list(edge=edge2), dtype=np.float32
        )

        plt.figure(figsize=(6, 6))
        plt.title(f"Comparison Edges {edge1.id} and {edge2.id}")
        plt.scatter(points1_np[:, 0], points1_np[:, 1], c="blue", label="Set 1")
        plt.scatter(points2_np[:, 0], points2_np[:, 1], c="red", label="Set 2")
        plt.legend()
        plt.gca().invert_yaxis()
        plt.grid(True)
        plt.savefig(f"ComparisonEdges{edge1.id}and{edge2.id}.png")

    def calculate_hausdorf_distance(self, edge1: Edge, edge2: Edge) -> float:
        cnt1 = np.array(self._get_points_as_tuple_list(edge=edge1), dtype=np.float32).reshape(
            -1, 1, 2
        )
        cnt2 = np.array(self._get_points_as_tuple_list(edge=edge2), dtype=np.float32).reshape(
            -1, 1, 2
        )
        distance = self.hd.computeDistance(cnt1, cnt2)
        return distance

    def match_all_edges(self) -> EdgeMatchMatrix:
        """
        Computes a matrix of Hausdorff distances between each pair of edges,
        assigning a large constant value for self-comparisons.
        """
        edge_match_list: List[List[float]] = []

        for source_edge in self.sorted_edges:
            similarity_row = [
                (
                    10000
                    if source_edge.id == target_edge.id
                    else self.calculate_hausdorf_distance(edge1=source_edge, edge2=target_edge)
                )
                for target_edge in self.sorted_edges
            ]
            edge_match_list.append(similarity_row)

        edge_match_array: NDArray[np.float32] = np.array(edge_match_list)
        return EdgeMatchMatrix(self.sorted_edge_ids, edge_match_array)

    def match(self, edge1: Edge, edge2: Edge) -> float:
        raise NotImplementedError

    def straight_edge(self) -> Edge:
        raise NotImplementedError

    def straight_edge(self) -> Edge:
        raise NotImplementedError


if __name__ == "__main__":
    from puzzle_solver.test_data import get_puzzle

    puzzle = get_puzzle(rows=5, cols=5)
    puzzle.normalize()
    """
    #Todo: Is there a problem regarding duplicated edge ids?
    from collections import Counter
    edge_ids = [edge.id for edge in puzzle.get_edges()]
    counter = Counter(edge_ids)
    duplicates = [point for point, count in counter.items() if count > 1]
    """
    edge_matcher = BitmapEdgeMatcher(puzzle=puzzle)
