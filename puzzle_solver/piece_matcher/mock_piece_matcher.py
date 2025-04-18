import math
from copy import deepcopy
from typing import Callable

from puzzle_solver.edge_matcher import (
    CompositeEdgeMatcher,
    EdgeMatchingAlgorithm,
    create_edge_match_matrix,
)
from puzzle_solver.model.edge_index import to_edge_index
from puzzle_solver.model import Puzzle, Edge
from puzzle_solver.model.point import Point
from puzzle_solver.piece_matcher import PieceContext, PieceMatchResult, PieceMatcher

PIECE_RETURN_COUNT = 10


class StraightEdge(Edge):
    pass


class MockPieceMatcher(PieceMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle = deepcopy(puzzle)
        self.puzzle.normalize()
        self.edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK], puzzle)

        edges: list[Edge] = []
        for piece in self.puzzle:
            for edge in piece.edges:
                edges.append(edge)

        self.edge_match_matrix = create_edge_match_matrix(self.edge_matcher.match, self.puzzle)
        self.straight_edge_probabilities = compute_straight_edge_probabilities(edges)

    def get_straight_edge(self) -> Edge:
        return StraightEdge([], "straight")

    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        combined_probabilities: dict[str, list[list[float]]] = (
            {}
        )  # stores probability for each by piece id
        for ctx_i, edge in enumerate(context):
            if edge is None:
                continue
            if isinstance(edge, StraightEdge):
                top_probabilities = self.straight_edge_probabilities
            else:
                index = self.edge_match_matrix.index_by_id[edge.id]
                top_probabilities = self.__get_top_probabilities(index)
            for top_i, top_prob in top_probabilities.items():
                piece_id = self.edge_match_matrix.meta_data_by_index[top_i].piece_id
                if piece_id not in combined_probabilities:
                    combined_probabilities[piece_id] = [
                        [0, 0, 0, 0],
                        [0, 0, 0, 0],
                        [0, 0, 0, 0],
                        [0, 0, 0, 0],
                    ]
                edge_nr = self.edge_match_matrix.meta_data_by_index[top_i].edge_index
                rotation = [0, 1, 2, 3][ctx_i - edge_nr]
                combined_probabilities[piece_id][rotation][ctx_i] = top_prob

        # mypy....
        def key_fn(item: tuple[str, list[list[float]]]) -> float:
            return max(sum(props) for props in item[1])

        top_matches = sorted(combined_probabilities.items(), key=key_fn, reverse=True)

        return [self.__get_result(match[0], match[1]) for match in top_matches]

    def __get_top_probabilities(self, index: int) -> dict[int, float]:
        row = self.edge_match_matrix.matrix[index].tolist()

        # mypy acrobatics
        def get_row(i: int) -> float:
            return float(row[i])

        sorted_indices: list[int] = sorted(range(len(row)), key=get_row, reverse=True)
        top_indices: list[int] = sorted_indices[: min(len(row), PIECE_RETURN_COUNT)]
        ret: dict[int, float] = {}
        for i in top_indices:
            ret[i] = float(row[i])
        return ret

    def __get_result(self, piece_id: str, probabilities: list[list[float]]) -> PieceMatchResult:
        best_orientation = 0
        best_probability: float = 0
        for orientation, orientation_probabilities in enumerate(probabilities):
            orientation_probability = sum(orientation_probabilities) / 4
            if orientation_probability > best_probability:
                best_probability = orientation_probability
                best_orientation = orientation
        return PieceMatchResult(piece_id, to_edge_index(best_orientation), best_probability)


def compute_straight_edge_probabilities(edges: list[Edge]) -> dict[int, float]:
    probabilities: dict[int, float] = {}
    get_y_values: Callable[[Point], float] = lambda it: it.y
    for i, e in enumerate(edges):
        probabilities[i] = math.exp(-abs(sum(map(get_y_values, e.points))))
    return probabilities
