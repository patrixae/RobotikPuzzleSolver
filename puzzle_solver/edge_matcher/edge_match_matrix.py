import os
from dataclasses import dataclass
from typing import Callable, cast
import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray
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
    def __init__(self, matcher: Callable[[Edge, Edge], float], edges: list[EdgeAttributes]):
        self.index_by_id: dict[str, int] = {}
        self.piece_ids: set[str] = set()
        self.meta_data_by_index: list[EdgeAttributes] = []
        self.matrix: NDArray[np.float32] = cast(
            NDArray[np.float32],
            np.zeros((len(edges), len(edges)), dtype=np.float32),
        )
        self._compute_edge_matrix(matcher, edges)

    def _compute_edge_matrix(
        self, matcher: Callable[[Edge, Edge], float], edges: list[EdgeAttributes]
    ) -> None:
        for i, edge1 in enumerate(edges):
            self.index_by_id[edge1.edge.id] = i
            self.piece_ids.add(edge1.piece_id)
            self.meta_data_by_index.append(edge1)
            for j, edge2 in enumerate(edges):
                if i == j:
                    continue
                prob: float = matcher(edge1.edge, edge2.edge)
                self.matrix[i][j] = prob

    @property
    def piece_count(self) -> int:
        return len(self.piece_ids)

    def plot_heatmap(self, filename: str) -> None:
        fig, ax = plt.subplots()
        matrix: list[list[float]] = self.matrix.tolist()  # type: ignore
        ax.imshow(matrix)

        # Show all ticks and label them with the respective list entries
        labels = [self.meta_data_by_index[i].edge.id for i in range(len(matrix))]
        ax.set_xticks(
            range(len(matrix)),
            labels=labels,
            rotation=90,
            ha="right",
            rotation_mode="anchor",
            fontsize=2,
        )
        ax.set_yticks(range(len(matrix)), labels=labels, fontsize=2)

        # Loop over data dimensions and create text annotations.
        for i, row in enumerate(matrix):
            for j, value in enumerate(row):
                ax.text(
                    j,
                    i,
                    f".{round(float(value)*10)}",
                    ha="center",
                    va="center",
                    color="w",
                    fontsize=1,
                )
        fig.tight_layout()
        base_dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base_dir, f"../../test_results/heatmap-{filename}.png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fig.savefig(path, bbox_inches="tight", dpi=1000)


def create_edge_match_matrix(
    edge_matcher: Callable[[Edge, Edge], float], puzzle: Puzzle
) -> EdgeMatchMatrix:
    return EdgeMatchMatrix(
        edge_matcher,
        [ea for piece in puzzle for ea in EdgeAttributes.from_piece(piece)],
    )


def create_edge_match_matrices(
    edge_matcher: Callable[[Edge, Edge], float], puzzle: Puzzle
) -> tuple[EdgeMatchMatrix, EdgeMatchMatrix]:
    """Returns two EdgeMatchMatrices one for Frame Edges and one for inner ones"""
    inner: list[EdgeAttributes] = []
    frame: list[EdgeAttributes] = []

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
    return (EdgeMatchMatrix(edge_matcher, frame), EdgeMatchMatrix(edge_matcher, inner))
