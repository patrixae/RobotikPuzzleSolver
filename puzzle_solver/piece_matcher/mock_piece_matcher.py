import math
from copy import deepcopy

from puzzle_solver.test_data.generator.edge_generator import generate_straight_edge_between
from puzzle_solver.edge_matcher import EdgeMatchMatrix
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.model.edge import Edge
from puzzle_solver.piece_matcher import PieceContext, PieceMatchResult, PieceMatcher

piece_return_count = 10

class StraightEdge(Edge):
    pass

class MockPieceMatcher(PieceMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle = deepcopy(puzzle)
        self.puzzle.normalize()

        edges = []
        self.piece_id_by_index = {}
        self.indices_by_edge_id = {}
        self.edge_number_by_index = {}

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

    def get_straight_edge(self)->Edge:
        return StraightEdge([], "straight")

    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        combined_probabilities: dict[int, float] = {}
        context_size = context.get_context_size()
        for edge in context:
            if edge is None:
                continue
            if isinstance(edge, StraightEdge):
                top_propabilities = self.straight_edge_probabilities
            else:
                index = self.indices_by_edge_id[edge.id]
                top_propabilities = self.__get_top_probabilities(index)
            for top_i, top_prob in top_propabilities.items():
                if top_i not in combined_probabilities:
                    combined_probabilities[top_i] = 0
                combined_probabilities[top_i] += top_prob / context_size
        top_matches = sorted(
            combined_probabilities.items(), key=lambda it: it[1], reverse=True
        )
        return [self.__get_result(match[0], match[1]) for match in top_matches]

    def __get_result(self, index: int, propability: float) -> PieceMatchResult:
        return PieceMatchResult(
            self.piece_id_by_index[index], self.edge_number_by_index[index], propability
        )

    def __get_top_probabilities(self, index: int) -> dict[int, float]:
        probabilities = self.edge_match_matrix[index]
        sorted_indices = sorted(
            range(len(probabilities)), key=lambda i: probabilities[i], reverse=True
        )
        top_indices = sorted_indices[: min(len(probabilities), piece_return_count)]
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
    diff_sum = sum([p.length() for p in diff.points])
    return math.exp(-diff_sum)

def compute_straight_edge_probabilities(edges: list[Edge]) -> dict[int, float]:
    probabilities: dict[int, float] = {}
    for i, e in enumerate(edges):
        probabilities[i] = math.exp(-sum(map(lambda it: it.y , e.points)))
    return probabilities
