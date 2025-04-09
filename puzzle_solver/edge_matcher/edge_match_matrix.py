from dataclasses import dataclass
from typing import List, Dict

import numpy as np
import pandas as pd

from puzzle_solver.model import Edge


@dataclass
class EdgeMatchMatrix:
    edge_ids: List[int]

    def __post_init__(self):
        self.edge_match_df: pd.DataFrame = pd.DataFrame(np.zeros((len(self.edge_ids), len(self.edge_ids))),
                                                        index=self.edge_ids,
                                                        columns=self.edge_ids)

    def set_similarity_score_for_edge_match_pair(self, source_edge: Edge, target_edge: Edge, similarity_score: float):
        """
        Sets the intersection of the source_edge and target_edge to the supplied similarity score.
        :param source_edge: source_edge describes a row
        :param target_edge: target_edge describes a column
        :param similarity_score: The similarity score of source_edge and target_edge.
        :return:
        """
        self.edge_match_df.loc[source_edge.id, target_edge.id] = similarity_score

    def get_all_edge_probabilities_for_one_edge(self, edge: Edge) -> pd.DataFrame:
        """
        Returns all probabilities that the supplied edge matches another edge.
        :param edge: The Edge to be matched.
        :return:
        """
        return self.edge_match_df.loc[[edge.id]]

    def get_highest_edge_probability_for_one_edge(self, edge: Edge) -> Dict[str, float]:
        """
        Returns the edge id and probability of the highest matched edge to the supplied edge.
        :param edge: The Edge to be matched.
        :return:
        """
        best_match: pd.Series = self.edge_match_df.loc[edge.id]
        return {"edge_id": best_match.idxmax(), "probability": best_match.max()}

    def get_specific_edge_pair_probability(self, source_edge: Edge, target_edge: Edge) -> np.float64:
        """
        Returns the probability value of an edge pair.
        :param source_edge: The row edge to be matched.
        :param target_edge: The column edge we want the
        :return:
        """
        return self.edge_match_df.loc[source_edge.id, target_edge.id]

    def normalize_matrix(self):
        """
        Normalizes the probabilities of each row/edge so that the sum of all columns is equal to one.
        Not really a softmax but the columns in a row divided by the sum of each row.
        Short Example:
        0 | 10  40  70
        Summed row:
        10+40+70 = 120
        Divided column values by summed row:
        1/12 + 4/12 + 7/12 = 1
        :return:
        """
        self.edge_match_df = self.edge_match_df.div(self.edge_match_df.sum(axis=1), axis=0)

    def remove_flat_edges(self, flat_edge_ids: List[int]):
        """
        Removes all flat edges from the matrix rows and columns.
        :param flat_edge_ids: A list of all flat edge ids to be removed.
        :return:
        """
        self.edge_match_df.drop(columns=flat_edge_ids, inplace=True)
        self.edge_match_df.drop(index=flat_edge_ids, inplace=True)
