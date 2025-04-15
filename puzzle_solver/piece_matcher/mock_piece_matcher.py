import math
from typing import Callable
from copy import deepcopy

from puzzle_solver.edge_matcher import EdgeMatchMatrix
from puzzle_solver.model.edge_index import to_edge_index
from puzzle_solver.model import Puzzle, Edge, Point
from puzzle_solver.piece_matcher import PieceContext, PieceMatchResult, PieceMatcher

PIECE_RETURN_COUNT = 10


class StraightEdge(Edge):
    pass


class MockPieceMatcher(PieceMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle = deepcopy(puzzle)
        self.puzzle.normalize()

        edges: list[Edge] = []
        self.piece_id_by_index: dict[int, str] = {}
        self.indices_by_edge_id: dict[str, int] = {}
        self.edge_number_by_index: dict[int, int] = {}

        i = 0
        for piece in self.puzzle:
            for edge_number, edge in enumerate(piece.edges):
                edges.append(edge)
                self.piece_id_by_index[i] = piece.id
                self.indices_by_edge_id[edge.id] = i
                self.edge_number_by_index[i] = edge_number
                i += 1
        self.edge_match_matrix = compute_match_matrix(edges)
        self.straight_edge_probabilities = compute_straight_edge_probabilities(edges)

    def get_straight_edge(self) -> Edge:
        return StraightEdge([], "straight")

    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        combined_probabilities: dict[str, list[list[float]]] = (
            {}
        )  # stores probability for each  by piece id
        for ctx_i, edge in enumerate(context):
            if edge is None:
                continue
            if isinstance(edge, StraightEdge):
                top_propabilities = self.straight_edge_probabilities
            else:
                index = self.indices_by_edge_id[edge.id]
                top_propabilities = self.__get_top_probabilities(index)
            for top_i, top_prob in top_propabilities.items():
                piece_id = self.piece_id_by_index[top_i]
                if piece_id not in combined_probabilities:
                    combined_probabilities[piece_id] = [
                        [0, 0, 0, 0],
                        [0, 0, 0, 0],
                        [0, 0, 0, 0],
                        [0, 0, 0, 0],
                    ]
                edge_nr = self.edge_number_by_index[top_i]
                rotation = [0, 1, 2, 3][ctx_i - edge_nr]
                combined_probabilities[piece_id][rotation][ctx_i] = top_prob
        key_fn: Callable[[tuple[str, list[list[float]]]], float] = lambda it: max(
            sum(props) for props in it[1]
        )
        top_matches = sorted(combined_probabilities.items(), key=key_fn, reverse=True)

        return [self.__get_result(match[0], match[1]) for match in top_matches]

    def __get_result(self, piece_id: str, propabilities: list[list[float]]) -> PieceMatchResult:
        best_orientation = 0
        best_probability: float = 0
        for orientation, orientation_probabilities in enumerate(propabilities):
            orientation_probability = sum(orientation_probabilities) / 4
            if orientation_probability > best_probability:
                best_probability = orientation_probability
                best_orientation = orientation

        return PieceMatchResult(piece_id, to_edge_index(best_orientation), best_probability)

    def __get_top_probabilities(self, index: int) -> dict[int, float]:
        probabilities = self.edge_match_matrix[index]
        get_probability_for_index: Callable[[int], float] = lambda i: probabilities[i]
        sorted_indices = sorted(
            range(len(probabilities)), key=get_probability_for_index, reverse=True
        )
        top_indices = sorted_indices[: min(len(probabilities), PIECE_RETURN_COUNT)]
        ret: dict[int, float] = {}
        for i in top_indices:
            ret[i] = probabilities[i]
        return ret


def compute_match_matrix(edges: list[Edge]) -> EdgeMatchMatrix:
    matrix: EdgeMatchMatrix = []
    for i, edge1 in enumerate(edges):
        row: list[float] = []
        for j, edge2 in enumerate(edges):
            if i == j:
                row.append(0)
            else:
                row.append(compare_edge(edge1, edge2))
        matrix.append(row)
    return matrix


def compare_edge(e1: Edge, e2: Edge) -> float:
    diff = e1 - e2
    diff_sum = sum(p.length() for p in diff.points)
    return math.exp(-diff_sum)


def compute_straight_edge_probabilities(edges: list[Edge]) -> dict[int, float]:
    probabilities: dict[int, float] = {}
    get_y_values: Callable[[Point], float] = lambda it: it.y
    for i, e in enumerate(edges):
        probabilities[i] = math.exp(-abs(sum(map(get_y_values, e.points))))
    return probabilities
