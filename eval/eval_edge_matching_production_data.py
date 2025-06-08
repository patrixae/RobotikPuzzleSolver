from collections import defaultdict
from copy import copy
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from eval.eval_ground_truth import GroundTruth
from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.edge_matcher.bitmap.edge_matcher import BitmapEdgeMatcher
from puzzle_solver.edge_matcher.bitmap_image.edge_matcher import ImageBitmapEdgeMatcher
from puzzle_solver.edge_matcher.composite_edge_matcher import instantiate
from puzzle_solver.edge_matcher.edge_match_algorithm import EdgeMatchingAlgorithm
from puzzle_solver.edge_matcher.edge_match_matrix import (
    create_edge_match_matrix,
    EdgeMatchMatrix,
)
import plotly.graph_objects as go

from puzzle_solver.model import Puzzle, Edge
from puzzle_solver.file_parser import get_puzzle as get_parsed_puzzle


class EdgeMatchAlgoEval:
    def __init__(self, puzzle: Puzzle, edge_match_algorithms: List[EdgeMatchingAlgorithm]):
        self.gt: GroundTruth = GroundTruth(puzzle=puzzle)
        self.edge_match_algorithms: List[EdgeMatchingAlgorithm] = edge_match_algorithms
        self.puzzle: Puzzle = puzzle
        self.emms: List[EdgeMatchMatrix] = self.get_emms()
        self.best_matches: Dict[str, List[(Edge, Edge)]] = defaultdict(list)

    def get_df_from_emm(self, emm: EdgeMatchMatrix) -> pd.DataFrame:
        name_by_index = {v: k for k, v in emm.index_by_id.items()}
        df = pd.DataFrame(emm.matrix)
        df.index = [name_by_index[i] for i in df.index]
        df.columns = [name_by_index[i] for i in df.columns]
        return df

    def get_emms(self) -> List[EdgeMatchMatrix]:
        emms: List[EdgeMatchMatrix] = []
        for edge_match_algorithm in self.edge_match_algorithms:
            edge_matcher = instantiate(alg=edge_match_algorithm, puzzle=self.puzzle)
            emm: EdgeMatchMatrix = create_edge_match_matrix(edge_matcher=edge_matcher.match, puzzle=self.puzzle,
                                                            name=edge_match_algorithm.name)
            emms.append(emm)
        return emms

    def calculate_overall_accuracy(self, emm: EdgeMatchMatrix) -> Dict[str, float]:
        print(f"Accuracy for {emm.name}")
        df = self.get_df_from_emm(emm=emm)
        top1_count = 0
        top2_count = 0
        top3_count = 0
        top5_count = 0
        top10_count = 0

        total_rows = len(df) - self.gt.outer_edges_amount
        for row_label, row in df.iterrows():
            sorted_row = row.sort_values(ascending=False)
            top_1 = sorted_row.head(1).index.tolist()
            top_2 = sorted_row.head(2).index.tolist()
            top_3 = sorted_row.head(3).index.tolist()
            top_5 = sorted_row.head(5).index.tolist()
            top_10 = sorted_row.head(10).index.tolist()
            self.best_matches[emm.name].append((row_label, top_1[0]))
            if self.gt.fit_edges.get(row_label) in top_1:
                top1_count += 1
            if self.gt.fit_edges.get(row_label) in top_2:
                top2_count += 1
            if self.gt.fit_edges.get(row_label) in top_3:
                top3_count += 1
            if self.gt.fit_edges.get(row_label) in top_5:
                top5_count += 1
            if self.gt.fit_edges.get(row_label) in top_10:
                top10_count += 1

        percent_in_top1 = (top1_count / total_rows) * 100
        percent_in_top2 = (top2_count / total_rows) * 100
        percent_in_top3 = (top3_count / total_rows) * 100
        percent_in_top5 = (top5_count / total_rows) * 100

        percent_in_top10 = (top10_count / total_rows) * 100
        return {
            "top1_count": top1_count,
            "top5_count": top5_count,
            "top10_count": top10_count,
            "total_rows": total_rows,
            "percent_in_top1": percent_in_top1,
            "percent_in_top2": percent_in_top2,
            "percent_in_top3": percent_in_top3,
            "percent_in_top5": percent_in_top5,
            "percent_in_top10": percent_in_top10
        }

    def get_composite_values(self, emms: List[EdgeMatchMatrix]) -> EdgeMatchMatrix:
        matrix = emms[0].matrix
        for emm in emms[1:]:
            matrix += emm.matrix
        matrix: NDArray[np.float64] = matrix / len(emms)
        composite_emm: EdgeMatchMatrix = copy(emms[0])
        composite_emm.matrix = matrix
        composite_emm.name = EdgeMatchingAlgorithm.MOCK.name
        self.emms.append(composite_emm)
        return composite_emm

    def plot_interactive_histogram(self, edge_match_matrix: EdgeMatchMatrix):
        """
        Plots an interactive histogram for each row of the given DataFrame using Plotly.
        Dropdown allows selection of rows. Bars are annotated and have custom hover info.
        """
        df = self.get_df_from_emm(emm=edge_match_matrix)
        data = []
        row_names = []
        for idx, row in df.iterrows():
            sorted_row = row.sort_values(ascending=False)
            row_names.append(idx)
            data.append((sorted_row.index.tolist(), sorted_row.values.tolist()))

        fig = go.Figure()

        for i, (columns, values) in enumerate(data):
            row_name = row_names[i]
            edge_to_highlight = self.gt.fit_edges.get(row_name)

            # Assign color: red if column matches the highlight, blue otherwise
            colors = ["red" if col == edge_to_highlight else "blue" for col in columns]

            fig.add_trace(
                go.Bar(
                    x=columns,
                    y=values,
                    visible=(i == 0),
                    name=row_name,
                    marker=dict(color=colors),
                    hovertemplate="EdgeID: %{x}<br>Similarity: %{y:.2f}<extra></extra>",
                )
            )

        # Precompute annotation sets for each row
        annotations_by_row = []
        for _, (columns, values) in enumerate(data):
            annotations = []
            for j, (x, y) in enumerate(zip(columns, values)):
                annotations.append(
                    dict(
                        x=j,
                        y=y + 0.02 if j % 2 == 0 else y - 0.02,
                        text=f"{y:.2f}",
                        showarrow=False,
                        font=dict(size=10),
                        yanchor="bottom" if j % 2 == 0 else "top",
                    )
                )
            annotations_by_row.append(annotations)

        # Create dropdown buttons
        dropdown_buttons = []
        for i, name in enumerate(row_names):
            visible = [j == i for j in range(len(row_names))]

            dropdown_buttons.append(
                dict(
                    label=name,
                    method="update",
                    args=[
                        {"visible": visible},
                        {
                            "annotations": annotations_by_row[i],
                            "title": f"Histogram for {name}",
                        },
                    ],
                )
            )

        # Final layout update
        fig.update_layout(
            updatemenus=[
                dict(
                    active=0,
                    buttons=dropdown_buttons,
                    x=0.5,
                    xanchor="center",
                    y=1.15,
                    yanchor="top",
                )
            ],
            title=f"Histogram for {edge_match_matrix.name}",
            xaxis_title="EdgeID",
            yaxis_title="Similarity",
            height=500,
            margin=dict(t=100),
            annotations=annotations_by_row[0],
        )

        fig.show()

    def check_specific_edge_match(self, matcher: EdgeMatcher, edge1: Edge, edge2: Edge):
        result = matcher.match(edge1, edge2, plot=True)


if __name__ == "__main__":
    path_to_puzzle_json_other = f"{Path(__file__).parent}/../sample_data/puzzle_104/data.json"
    parsed_puzzle = get_parsed_puzzle(path_to_puzzle_json_other)
    GroundTruth(parsed_puzzle)
    edge_match_algorithms: List[EdgeMatchingAlgorithm] = [
        # EdgeMatchingAlgorithm.FRECHET,
        # EdgeMatchingAlgorithm.HAUSDORFF,
        # EdgeMatchingAlgorithm.EDGEDISTANCE,
        # EdgeMatchingAlgorithm.EUCLIDEAN,
        # EdgeMatchingAlgorithm.BITMAP,
        EdgeMatchingAlgorithm.BITMAP_IMAGE,
    ]
    edge_eval: EdgeMatchAlgoEval = EdgeMatchAlgoEval(
        puzzle=parsed_puzzle, edge_match_algorithms=edge_match_algorithms
    )
    for emm in edge_eval.emms:
        #edge_eval.plot_interactive_histogram(emm)
        print(edge_eval.calculate_overall_accuracy(emm))
    # matcher = ImageBitmapEdgeMatcher(parsed_puzzle)
    # for origin, bestmatch in edge_eval.best_matches["BITMAP_IMAGE"]:
    #     all_edges = parsed_puzzle.get_edges()
    #     orign_edge = [edge for edge in all_edges if edge.id == origin][0]
    #     bestmatch_edge = [edge for edge in all_edges if edge.id == bestmatch][0]
    #     try:
    #         groundtruth = [edge for edge in all_edges if edge.id == edge_eval.gt.fit_edges[orign_edge.id]][0]
    #     except KeyError:
    #         #print("Skipping", orign_edge.id)
    #         continue
    #     #print("Aktuelle edge", orign_edge.id)
    #     edge_eval.check_specific_edge_match(matcher, orign_edge, bestmatch_edge)
    #     edge_eval.check_specific_edge_match(matcher, orign_edge, groundtruth)

# {'top1_count': 295, 'top5_count': 364, 'top10_count': 373, 'total_rows': 374, 'percent_in_top1': 78.87700534759358, 'percent_in_top2': 89.3048128342246, 'percent_in_top3': 94.38502673796792, 'percent_in_top5': 97.32620320855615, 'percent_in_top10': 99.73262032085562} Withjout hull
# {'top1_count': 295, 'top5_count': 364, 'top10_count': 373, 'total_rows': 374, 'percent_in_top1': 78.87700534759358, 'percent_in_top2': 89.3048128342246, 'percent_in_top3': 94.38502673796792, 'percent_in_top5': 97.32620320855615, 'percent_in_top10': 99.73262032085562} mit hull