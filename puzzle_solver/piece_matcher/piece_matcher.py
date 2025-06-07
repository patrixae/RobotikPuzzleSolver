from copy import deepcopy
from puzzle_solver.edge_matcher.edge_match_matrix import EdgeMatchMatrix
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.model.edge_index import to_edge_index
from puzzle_solver.model import Edge
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.piece_matcher.piece_context import PieceContext
from puzzle_solver.piece_matcher.piece_match_result import PieceMatchResult

PIECE_RETURN_COUNT = 20


class StraightEdge(Edge):
    pass


class PieceMatcher:
    def __init__(self, edge_match_matrix: EdgeMatchMatrix, puzzle: Puzzle):
        self.edge_match_matrix = edge_match_matrix
        self.puzzle = puzzle
        edges: list[Edge] = [edge_attr.edge for edge_attr in edge_match_matrix.meta_data_by_index]
        self.straight_edge_probabilities = compute_straight_edge_probabilities(edges)

    def get_straight_edge(self) -> Edge:
        e = StraightEdge([], "straight", piece_id="straight_edge")
        e.type = EdgeType.OUTER
        return e

    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        combined_probabilities: dict[str, list[list[float]]] = (
            {}
        )  # stores probability for each by piece id
        for ctx_i, edge in enumerate(context):
            if edge is None:
                continue
            if edge.type == EdgeType.OUTER:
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
        matches = [self.__get_result(match[0], match[1], context.size()) for match in top_matches]
        return self.filter_impossible_matches(context, matches)

    def filter_impossible_matches(
        self, context: PieceContext, matches: list[PieceMatchResult]
    ) -> list[PieceMatchResult]:
        filtered_matches = []
        for match in matches:
            piece = deepcopy(self.puzzle.get_piece(match.id))
            piece.rotate_n_times(match.piece_orientation)
            if (
                context.bottom_edge
                and context.bottom_edge.type == piece.bottom_edge.type
                and context.bottom_edge.type != EdgeType.OUTER
            ):
                continue
            if (
                context.top_edge
                and context.top_edge.type == piece.top_edge.type
                and context.top_edge.type != EdgeType.OUTER
            ):
                continue
            if (
                context.right_edge
                and context.right_edge.type == piece.right_edge.type
                and context.right_edge.type != EdgeType.OUTER
            ):
                continue
            if (
                context.left_edge
                and context.left_edge.type == piece.left_edge.type
                and context.left_edge.type != EdgeType.OUTER
            ):
                continue
            filtered_matches.append(match)
        return filtered_matches

    def __get_top_probabilities(self, index: int) -> dict[int, float]:
        row = self.edge_match_matrix.matrix[index].tolist()

        # mypy acrobatics
        def get_row(i: int) -> float:
            return float(row[i])

        sorted_indices: list[int] = sorted(range(len(row)), key=get_row, reverse=True)
        top_indices: list[int] = sorted_indices[: min(len(row), PIECE_RETURN_COUNT)]
        # top_indices: list[int] = sorted_indices
        ret: dict[int, float] = {}
        for i in top_indices:
            ret[i] = float(row[i])
        return ret

    def __get_result(
        self, piece_id: str, probabilities: list[list[float]], ctx_size: int
    ) -> PieceMatchResult:
        best_orientation = 0
        best_probability: float = 0
        for orientation, orientation_probabilities in enumerate(probabilities):
            orientation_probability = sum(orientation_probabilities) / ctx_size
            if orientation_probability > best_probability:
                best_probability = orientation_probability
                best_orientation = orientation
        return PieceMatchResult(piece_id, to_edge_index(best_orientation), best_probability)

    @property
    def piece_count(self) -> int:
        return self.edge_match_matrix.piece_count


def compute_straight_edge_probabilities(edges: list[Edge]) -> dict[int, float]:
    probs: dict[int, float] = {}
    for i, edge in enumerate(edges):
        probs[i] = 1 if edge.type == EdgeType.OUTER else 0
    return probs
