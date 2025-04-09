from typing import List, Dict, Optional, cast, Union
from numpy.typing import NDArray
import numpy as np
import pandas as pd
from puzzle_solver.model import Edge


class EdgeMatchMatrix:

    def __init__(self, sorted_edge_ids: List[int], matrix: NDArray[np.float32]):
        """
        :param sorted_edge_ids:
        :param matrix: 2D Matrix in the same order as sorted_edge_ids.
        """
        # Indicates whether the matrix has already been normalized.
        self.is_normalized = False
        self.sorted_edge_ids = sorted_edge_ids
        self.edge_match_df: pd.DataFrame = self.init_edge_match_df(matrix)

    def init_edge_match_df(self, matrix: NDArray[np.float32]) -> pd.DataFrame:
        assert matrix.shape == (len(self.sorted_edge_ids), len(self.sorted_edge_ids))
        return pd.DataFrame(matrix, index=self.sorted_edge_ids, columns=self.sorted_edge_ids)

    def set_similarity_score_for_edge_match_pair(
        self, row_edge: Edge, column_edge: Edge, similarity_score: Optional[float]
    ) -> None:
        """
        Sets the intersection of the source_edge and target_edge to the supplied similarity score.
        :param row_edge: source_edge describes a row
        :param column_edge: target_edge describes a column
        :param similarity_score: The similarity score of source_edge and target_edge.
        :return:
        """
        self.edge_match_df.loc[row_edge.id, column_edge.id] = similarity_score

    def get_all_edge_similarity_scores_for_one_edge(self, edge: Edge) -> pd.DataFrame:
        """
        Returns all similarity_scores that the supplied edge matches another edge.
        :param edge: The Edge to be matched.
        :return:
        """
        return self.edge_match_df.loc[[int(edge.id)]]

    def get_highest_edge_similarity_score_for_one_edge(
        self, edge: Edge, low_value_indicates_match: bool = True
    ) -> Dict[str, Union[str, int, float]]:
        """
        Returns the edge id and similarity_score of the highest matched edge to the supplied edge.
        :param edge: The Edge to be matched.
        :param low_value_indicates_match: The smallest value indicates the best match, not the greatest one.
        :return:
        """
        best_match: pd.Series[float] = cast(pd.Series[float], self.edge_match_df.loc[edge.id])
        if low_value_indicates_match:
            return {"edge_id": best_match.idxmin(), "similarity_score": best_match.min()}
        return {"edge_id": best_match.idxmax(), "similarity_score": best_match.max()}

    def get_specific_edge_pair_similarity_score(self, row_edge: Edge, column_edge: Edge) -> float:
        """
        Returns the similarity_score value of an edge pair.
        :param row_edge: The row edge to be matched.
        :param column_edge: The column edge we want the
        :return:
        """
        return cast(float, self.edge_match_df.loc[int(row_edge.id), int(column_edge.id)])

    def normalize_matrix(self) -> None:
        """
        Normalizes the similarity_score of each row/edge so that the sum of all columns is equal to one.
        Not really a softmax but the columns in a row divided by the sum of each row.
        Short Example:
        0 | 10  40  70
        Summed row:
        10+40+70 = 120
        Divided column values by summed row:
        1/12 + 4/12 + 7/12 = 1
        :return:
        """
        if self.is_normalized:
            return
        self.is_normalized = True

        row_sums: pd.Series[float] = self.edge_match_df.sum(axis=1)
        self.edge_match_df = self.edge_match_df.div(row_sums, axis=0)

    def remove_flat_edges(self, flat_edge_ids: List[int]) -> None:
        """
        Removes all flat edges from the matrix rows and columns.
        :param flat_edge_ids: A list of all flat edge ids to be removed.
        :return:
        """
        self.edge_match_df.drop(columns=flat_edge_ids, inplace=True)
        self.edge_match_df.drop(index=flat_edge_ids, inplace=True)
