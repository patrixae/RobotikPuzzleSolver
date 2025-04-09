from typing import List, Optional

import numpy as np

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge, Puzzle
from puzzle_solver.edge_matcher.edge_match_matrix import EdgeMatchMatrix


class BitmapEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle: Puzzle = puzzle
        self.sorted_edges = sorted(self.puzzle.get_edges(), key=lambda edge: int(edge.id))
        self.sorted_edge_ids: List[int] = [int(edge.id) for edge in self.sorted_edges]
        self.edgeMatchMatrix: EdgeMatchMatrix = self.match_all_edges()

    def match_all_edges(self):
        edge_match_list: List[List[float | Optional]] = []
        for row_edge in self.sorted_edges:
            row_similarity_values: List[float | Optional] = []
            for column_edge in self.sorted_edges:
                if row_edge.id == column_edge.id:
                    row_similarity_values.append(None)
                    continue
                # Todo: Implement similarity scoring.
                row_similarity_values.append(1)
            edge_match_list.append(row_similarity_values)
        edge_match_array = np.array(edge_match_list)
        return EdgeMatchMatrix(self.sorted_edge_ids, edge_match_array)

    def match(self, edge: Edge) -> Edge:
        raise NotImplementedError

    def straight_edge(self) -> Edge:
        raise NotImplementedError


if __name__ == '__main__':
    from puzzle_solver.test_data import get_puzzle

    puzzle = get_puzzle(rows=25, cols=10)

    """
    #Todo: Teilweise doppelte Ids bei den Edges?
    from collections import Counter
    fused_points = [edge.id for edge in puzzle.get_edges()]
    counter = Counter(fused_points)
    duplicates = [point for point, count in counter.items() if count > 1]
    """
    edge_matcher = BitmapEdgeMatcher(puzzle=puzzle)
    edge_matcher.match_all_edges()
    edge_matcher
