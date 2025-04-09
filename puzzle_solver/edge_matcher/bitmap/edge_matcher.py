import time
from typing import List, Optional, Tuple
import numpy as np
import matplotlib.pyplot as plt
from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge, Puzzle
from puzzle_solver.edge_matcher.edge_match_matrix import EdgeMatchMatrix
import cv2


class BitmapEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle: Puzzle = puzzle
        self.sorted_edges = sorted(self.puzzle.get_edges(), key=lambda edge: int(edge.id))
        self.sorted_edge_ids: List[int] = [int(edge.id) for edge in self.sorted_edges]
        self.edgeMatchMatrix: EdgeMatchMatrix = self.match_all_edges()

    def _get_points_as_tupled_list(self, edge: Edge) -> List[Tuple[float, float]]:
        edge_points = edge.get_points()
        return [(point.x, point.y) for point in edge_points]

    def visualise_edge_match(self, edge1: Edge, edge2: Edge):

        # Visualisierung der Punktmengen
        points1_np = np.array(self._get_points_as_tupled_list(edge=edge1))
        points2_np = np.array(self._get_points_as_tupled_list(edge=edge2))

        plt.figure(figsize=(6, 6))
        plt.scatter(points1_np[:, 0], points1_np[:, 1], c='blue', label='Set 1')
        plt.scatter(points2_np[:, 0], points2_np[:, 1], c='red', label='Set 2')
        plt.legend()
        plt.gca().invert_yaxis()  # Damit es wie Bildkoordinaten aussieht
        plt.grid(True)
        plt.savefig(str(time.time()) + ".png")

    def calculate_hausdorf_distance(self, edge1: Edge, edge2: Edge) -> float:

        cnt1 = np.array(self._get_points_as_tupled_list(edge=edge1), dtype=np.float32).reshape(-1, 1, 2)
        cnt2 = np.array(self._get_points_as_tupled_list(edge=edge2), dtype=np.float32).reshape(-1, 1, 2)

        # Hausdorff-Distanz berechnen
        hd = cv2.createHausdorffDistanceExtractor()
        distance = hd.computeDistance(cnt1, cnt2)

        return distance

    def match_all_edges(self):
        edge_match_list: List[List[float | Optional]] = []
        for row_edge in self.sorted_edges:
            current_row_similarity = 100000
            best_edge_row = None
            best_edge_col = None
            row_similarity_values: List[float | Optional] = []
            count = 0
            for column_edge in self.sorted_edges:
                if row_edge.id == column_edge.id:
                    row_similarity_values.append(10000)
                    count += 1
                    continue
                # Todo: Implement similarity scoring.
                row_similarity = self.calculate_hausdorf_distance(edge1=row_edge, edge2=column_edge)
                row_similarity_values.append(row_similarity)
                if (row_similarity < current_row_similarity):  # or (count == 99):
                    print(count)
                    best_edge_row = row_edge
                    best_edge_col = column_edge
                    current_row_similarity = row_similarity
                    print(current_row_similarity)
                    self.visualise_edge_match(edge1=best_edge_row, edge2=best_edge_col)

                    print()
                count += 1
            edge_match_list.append(row_similarity_values)
        edge_match_array = np.array(edge_match_list)
        return EdgeMatchMatrix(self.sorted_edge_ids, edge_match_array)

    def match(self, edge: Edge) -> Edge:
        raise NotImplementedError

    def straight_edge(self) -> Edge:
        raise NotImplementedError


if __name__ == '__main__':
    from puzzle_solver.test_data import get_puzzle

    puzzle = get_puzzle(rows=5, cols=5)
    puzzle.normalize()
    """
    #Todo: Teilweise doppelte Ids bei den Edges?
    from collections import Counter
    fused_points = [edge.id for edge in puzzle.get_edges()]
    counter = Counter(fused_points)
    duplicates = [point for point, count in counter.items() if count > 1]
    """
    edge_matcher = BitmapEdgeMatcher(puzzle=puzzle)
    edge_matcher.edgeMatchMatrix.normalize_matrix()
    edge_matcher
