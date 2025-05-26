# mypy: disable-error-code=assignment,index,dict-item
from dataclasses import dataclass
from pathlib import Path
import pickle
from typing import Callable, cast, Dict, Union, List
import numpy as np
import pandas as pd
from numpy.typing import NDArray
from pandas import Series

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
        self.meta_data_by_index: list[EdgeAttributes] = []
        self.matrix: NDArray[np.float32] = cast(
            NDArray[np.float32],
            np.zeros((len(edges), len(edges)), dtype=np.float32),
        )
        self.name: str = name
        self._compute_edge_matrix(matcher, edges)
        self.matrix_view: pd.DataFrame = self.get_matrix_as_df()

    def _compute_edge_matrix(
        self, matcher: Callable[[Edge, Edge], float], edges: list[EdgeAttributes]
    ) -> None:
        for i, edge1 in enumerate(edges):
            self.index_by_id[edge1.edge.id] = i
            self.piece_ids.add(edge1.piece_id)
            self.meta_data_by_index.append(edge1)
            for j, edge2 in enumerate(edges):
                if (i == j) or (self.matrix[j][i] != 0):
                    continue
                prob: float = matcher(edge1.edge, edge2.edge)
                self.matrix[i][j] = prob
                self.matrix[j][i] = prob

    def get_matrix_as_df(self) -> pd.DataFrame:
        name_by_index: dict[int, str] = {v: k for k, v in self.index_by_id.items()}
        df = pd.DataFrame(self.matrix)
        df.index = pd.Index([name_by_index[i] for i in df.index])
        df.columns = pd.Index([name_by_index[i] for i in df.columns])
        return df

    def get_all_scores_for_edge(self, edge: Edge) -> pd.DataFrame:
        """
        Returns all similarity_scores that the supplied edge matches another edge.
        :param edge: The Edge to be matched.
        :return:
        """
        return self.matrix_view.loc[[edge.id]] #type: ignore

    def get_highest_score_for_edge(self, edge: Edge) -> Dict[str, Union[str, int, float]]:
        """
        Returns the edge id and similarity_score of the highest matched edge to the supplied edge.
        :param edge: The Edge to be matched.
        :return:
        """
        best_match: Series[float] = cast(Series, self.matrix_view.loc[edge.id])
        return {"edge_id": best_match.idxmax(), "similarity_score": best_match.max()}

    def get_top_k_scores_for_edge(
        self, edge: Edge, k: int = 5
    ) -> List[Dict[str, Union[str, float]]]:
        """
        Returns the top k edge ids and their similarity scores for the supplied edge.
        :param edge: The Edge to be matched.
        :param k: Number of top matches to return.
        :return: A list of dictionaries with edge_id and similarity_score.
        """

        scores: pd.Series = cast(pd.Series, self.matrix_view.loc[edge.id])

        top_matches = scores.nlargest(k)

        return [
            {"edge_id": edge_id, "similarity_score": score}
            for edge_id, score in top_matches.items()
        ]

    def get_specific_edge_pair_score(self, edge1: Edge, edge2: Edge) -> float:
        """
        Returns the similarity_score value of an edge pair.
        :param edge1: The row edge to be matched.
        :param edge2: The column edge we want the
        :return:
        """
        return cast(float, self.matrix_view.loc[edge1.id, edge2.id])

    def normalize_rows(self) -> None:
        """
        Normalizes the similarity_score of each row/edge so that the sum of
        all columns is equal to one. Not really a softmax but the columns
         in a row divided by the sum of each row.
        Short Example:
        0 | 10  40  70
        Summed row:
        10+40+70 = 120
        Divided column values by summed row:
        1/12 + 4/12 + 7/12 = 1
        :return:
        """

        row_sums: pd.Series = self.matrix_view.sum(axis=1)
        self.matrix_view = self.matrix_view.div(row_sums, axis=0)

    def remove_edges(self, edge_ids: List[str]) -> None:
        """
        Removes all flat edges from the matrix rows and columns.
        :param edge_ids: A list of all flat edge ids to be removed.
        :return:
        """
        self.matrix_view.drop(columns=edge_ids, inplace=True)
        self.matrix_view.drop(index=edge_ids, inplace=True)

    @property
    def piece_count(self) -> int:
        return len(self.piece_ids)


def create_edge_match_matrix(
    edge_matcher: Callable[[Edge, Edge], float],
    puzzle: Puzzle,
    name: str = "Unnamed EdgeMatchMatrix",
) -> EdgeMatchMatrix:
    return EdgeMatchMatrix(
        edge_matcher,
        [ea for piece in puzzle for ea in EdgeAttributes.from_piece(piece)],
        name=name,
    )


def create_edge_match_matrices(
    edge_matcher: Callable[[Edge, Edge], float], puzzle: Puzzle, serialize: bool = False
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
    edge_match_matrices = (
        EdgeMatchMatrix(edge_matcher, frame),
        EdgeMatchMatrix(edge_matcher, inner),
    )
    if serialize:
        # serialize and store the edge match matrix
        path = Path("data/edge_match_matrices.pkl")
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "wb") as f:
            pickle.dump(edge_match_matrices, f)
    return edge_match_matrices
