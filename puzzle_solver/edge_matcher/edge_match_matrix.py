from dataclasses import dataclass
from pathlib import Path
import pickle
import os
from typing import Callable, cast
import numpy as np
from numpy.typing import NDArray

from puzzle_solver.edge_matcher.bounded_sorted_list import BoundedSortedList, Quadruple
from puzzle_solver.model import Edge, PuzzlePiece, Puzzle, EdgeType
from puzzle_solver.model.edge_index import EdgeIndex, to_edge_index


@dataclass
class EdgeAttributes:
    edge: Edge
    piece_id: str
    edge_index: EdgeIndex

    @staticmethod
    def from_piece(piece: PuzzlePiece) -> list["EdgeAttributes"]:
        return [EdgeAttributes(edge, piece.id, to_edge_index(i)) for i, edge in enumerate(piece)]


class EdgeMatchMatrix:
    def __init__(
        self,
        matcher: Callable[[Edge, Edge], float],
        edges: list[EdgeAttributes],
        name: str = "Unnamed EdgeMatchMatrix",
    ):
        self.index_by_id: dict[str, int] = {}
        self.piece_ids: set[str] = set()
        self.edges_connecting_pieces: dict[str, dict[str, list[tuple[int, int]]]] = {}
        self.meta_data_by_index: list[EdgeAttributes] = []
        self.matrix: NDArray[np.float32] = cast(
            NDArray[np.float32],
            np.zeros((len(edges), len(edges)), dtype=np.float32),
        )
        self.name: str = name
        self._compute_edge_matrix(matcher, edges)
        self.frame_piece_count = len([edge for edge in edges if edge.edge.type == EdgeType.OUTER]) - 4

    def _compute_edge_matrix(
        self, matcher: Callable[[Edge, Edge], float], edges: list[EdgeAttributes]
    ) -> None:
        last_print: float = 0
        total_calculations = len(edges) * (len(edges) - 1) / 2
        calculations = 0
        print("Calculating edge matrix")
        for i, edge1 in enumerate(edges):
            self.index_by_id[edge1.edge.id] = i
            self.piece_ids.add(edge1.piece_id)
            self.meta_data_by_index.append(edge1)
            for j in range(i + 1, len(edges)):
                prob: float = 0.0
                edge2 = edges[j]
                if edge1.piece_id != edge2.piece_id:
                    prob = matcher(edge1.edge, edge2.edge)
                self.matrix[i][j] = prob
                self.matrix[j][i] = prob
                self.edges_connecting_pieces \
                    .setdefault(edge1.piece_id, {}) \
                    .setdefault(edge2.piece_id, []) \
                    .extend([(i,j), (j,i)])
                self.edges_connecting_pieces \
                    .setdefault(edge2.piece_id, {}) \
                    .setdefault(edge1.piece_id, []) \
                    .extend([(i,j), (j,i)])
                calculations += 1
                progress = (calculations / total_calculations) * 100
                if progress - last_print >= 5:
                    last_print = progress // 5 * 5
                    print(f"Calculating edge matrix {last_print:.0f}%")
        print("Done calculating edge matrix")

    @property
    def piece_count(self) -> int:
        return len(self.piece_ids)
    
    def normalize_rows(self) -> None:
        self.matrix = self.matrix / self.matrix.sum(axis=1, keepdims=True)

    def exponentiate(self) -> None:
        self.matrix = np.exp(self.matrix)

    def quadruple_filter(self)->None:
        self.exponentiate()
        self.normalize_rows()
        pmm, piece_ids = self.to_piece_match()
        approx_quadruples = pmm.shape[0]*4 - 2 * self.frame_piece_count - 4 # every piece in the middle is in 4 quadruples (except for edges 2 and corners 1)
        quadruples = BoundedSortedList(lambda q: q.match_val, approx_quadruples)
        for x1 in range(pmm.shape[0]):
            for y1 in range(pmm.shape[0]):
                for x2 in range(x1+1, pmm.shape[0]):
                    for y2 in range(y1+1, pmm.shape[0]):
                        match_val = pmm[x1][y1] + pmm[x1][y2] + pmm[x2][y1] + pmm[x2][y2]
                        quadruples.add(Quadruple(match_val, x1, x2, y1, y2))
        mat = np.zeros_like(pmm, dtype=np.float32)
        for i, quad in enumerate(quadruples):
            fact = 1 + (1 - i / len(quadruples)) * 0.1
            mat[quad.x1][quad.y1] = fact
            mat[quad.x2][quad.y1] = fact
            mat[quad.x1][quad.y2] = fact
            mat[quad.x2][quad.y2] = fact
        self.increase_quadruples(mat, piece_ids)

    def increase_quadruples(self, quads: NDArray[np.float32], id_by_index: list[str])->None:
        for i, row in enumerate(quads):
            for j, fact in enumerate(row):
                id_1 = id_by_index[i]
                id_2 = id_by_index[j]
                indices_to_increase = indices_to_increase = [
                    *self.edges_connecting_pieces[id_1][id_2],
                    *self.edges_connecting_pieces[id_2][id_1],
                ]
                for edge_i, edge_j in indices_to_increase:
                    self.matrix[edge_i][edge_j]*=fact

    def cutoff(self, k: int = 10) -> None:
        """will set but the top k to 0"""
        result = np.zeros_like(self.matrix)
        row_indices = np.arange(self.matrix.shape[0])[:, None]
        top_k_indices = np.argpartition(self.matrix, -k, axis=1)[:, -k:]
        result[row_indices, top_k_indices] = self.matrix[row_indices, top_k_indices]
        self.matrix = result

    def pairwise_gain(self) -> None:
        piece_match, piece_id_by_index = self.to_piece_match()

    def to_piece_match(self) -> tuple[NDArray[np.float32], list[str]]:
        index_by_piece_id: dict[str, int] = {}
        index = 0
        piece_id_by_index: list[str] = []
        for meta in self.meta_data_by_index:
            if meta.piece_id not in index_by_piece_id:
                index_by_piece_id[meta.piece_id] = index
                piece_id_by_index.append(meta.piece_id)
                index += 1

        piece_count = len(piece_id_by_index)
        distances = np.zeros((piece_count, piece_count), dtype=np.float32)
        for i, row in enumerate(self.matrix):
            for j, match in enumerate(row):  # type: ignore
                if EdgeType.OUTER in (
                    self.meta_data_by_index[i].edge.type,
                    self.meta_data_by_index[j].edge.type,
                ):
                    continue
                i_piece = self.meta_data_by_index[i].piece_id
                j_piece = self.meta_data_by_index[j].piece_id
                if i_piece == j_piece:
                    # no self matches
                    continue
                i_piece_idx = index_by_piece_id[i_piece]
                j_piece_idx = index_by_piece_id[j_piece]
                distances[i_piece_idx][j_piece_idx] = max(
                    distances[i_piece_idx][j_piece_idx], match
                )
        return distances, piece_id_by_index

def create_edge_match_matrix(
    edge_matcher: Callable[[Edge, Edge], float],
    puzzle: Puzzle,
    name: str = "Unnamed EdgeMatchMatrix",
) -> EdgeMatchMatrix:
    path = Path(__file__).parent / Path("../../data/edge_match_matrix.pkl")
    if os.getenv("MATRIX_CACHE") and path.exists():
        with open(path, "rb") as f:
            return pickle.load(f)

    matrix = EdgeMatchMatrix(
        edge_matcher,
        [ea for piece in puzzle for ea in EdgeAttributes.from_piece(piece)],
        name=name,
    )
    if os.getenv("MATRIX_CACHE"):
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "wb") as f:
            pickle.dump(matrix, f)

    return matrix


def create_edge_match_matrices(
    edge_matcher: Callable[[Edge, Edge], float], puzzle: Puzzle
) -> tuple[EdgeMatchMatrix, EdgeMatchMatrix]:
    """Returns two EdgeMatchMatrices one for Frame Edges and one for inner ones"""
    inner: list[EdgeAttributes] = []
    frame: list[EdgeAttributes] = []
    path = Path(__file__).parent / Path("../../data/edge_match_matrices.pkl")

    if os.getenv("MATRIX_CACHE") and path.exists():
        with open(path, "rb") as f:
            return pickle.load(f)

    frame_pieces: int = 0
    for piece in puzzle:
        borders = 0
        piece_attributes = EdgeAttributes.from_piece(piece)
        for i, edge in enumerate(piece_attributes):
            if edge.edge.type == EdgeType.OUTER:
                borders |= 1 << i  # set bit at pos

        if borders:
            frame_pieces += 1
            bit_count = bin(borders).count("1")  # count marked frame edges

            if bit_count == 1:  # single frame edge
                idx = next(k for k in range(4) if borders & (1 << k))
                opposite_index = (idx + 2) % 4
                opposite = piece_attributes.pop(opposite_index)
                inner.append(opposite)
                frame += piece_attributes
            elif bit_count == 2:  # two frame edges
                frame += piece_attributes
            else:  # 3+ frame
                raise TypeError("Piece with more than two frame borders")
        else:  # No frame edges -> all inner
            inner += piece_attributes
    edge_match_matrices = (
        EdgeMatchMatrix(edge_matcher, frame),
        EdgeMatchMatrix(edge_matcher, inner),
    )

    if os.getenv("MATRIX_CACHE"):
        # serialize and store the edge match matrix
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "wb") as f:
            pickle.dump(edge_match_matrices, f)

    return edge_match_matrices


def print_edge_match_matrix(edge_match_matrix: EdgeMatchMatrix) -> None:
    for row in edge_match_matrix.matrix:
        s_row = sorted(row, reverse=True)
        top_probs = [round(float(x), 3) for x in s_row[:5]]
        print(top_probs)
