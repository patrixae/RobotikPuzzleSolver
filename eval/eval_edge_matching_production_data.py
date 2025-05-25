from copy import copy
from typing import Dict, List

import numpy as np
import pandas as pd
from numpy._typing import NDArray

from puzzle_solver.edge_matcher.composite_edge_matcher import instantiate
from puzzle_solver.edge_matcher.composite_edge_matcher import EdgeMatchingAlgorithm
from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrix, EdgeMatchMatrix
import plotly.graph_objects as go

from puzzle_solver.model import Edge, Puzzle, EdgeType
from puzzle_solver.file_parser import get_puzzle as get_parsed_puzzle


class GroundTruth:
    def __init__(self, puzzle: Puzzle):
        self.puzzle: Puzzle = puzzle
        self.fit_edges: Dict[Edge, Edge] = self.find_fitting_edges()
        self.outer_edges_amount: int = 0

    def _parse_piece_id(self, piece_id):
        # Assumes format like p11 = row 1, column 1; max 9x9 grid
        if not piece_id.startswith("p") or len(piece_id) != 3:
            raise ValueError(f"Invalid piece id format: {piece_id}")
        row: int = int(piece_id[1])
        col: int = int(piece_id[2])
        return row, col

    def find_fitting_edges(self) -> Dict[Edge, Edge]:
        """
        Considering that each puzzle can be seen as a 2D grid of puzzle pieces,
        each right edge should be able to be matched to a a left edge and
        each bottom edge should be able to be matched to fitting top edge,
        with the exception being border pieces.
        Attention: This approach to find fitting edges will only work for a puzzle with a maximum size of 9 by 9 as there
        is no way to determine whether a digit is supposed to be a row or column index.
        E.g.: p11 is row 1 column 1
              p111 could be row 11 column 1, row 1 column 11

        """
        piece_positions = {}
        for piece in self.puzzle.pieces:
            row, col = self._parse_piece_id(piece.id)
            piece_positions[(row, col)] = piece

        matches: Dict[str, List[Edge]] = {
            "right": [],
            "bottom": [],
            "left": [],
            "top": []
        }
        for (row, col), piece in piece_positions.items():
            # Right neighbor
            right = (row, col + 1)
            if right in piece_positions:
                matches["right"].append((piece.right_edge, piece_positions[right].left_edge))

            # Bottom neighbor
            bottom = (row + 1, col)
            if bottom in piece_positions:
                matches["bottom"].append((piece.bottom_edge, piece_positions[bottom].top_edge))

            # Left neighbor
            left = (row, col - 1)
            if left in piece_positions:
                matches["left"].append((piece.left_edge, piece_positions[left].right_edge))

            # Top neighbor
            top = (row - 1, col)
            if top in piece_positions:
                matches["top"].append((piece.top_edge, piece_positions[top].bottom_edge))

        result = {match[0].id: match[1].id for sublist in matches.values() for match in sublist}
        self.outer_edges_amount = len(self.puzzle.get_edges()) - len(result)
        return result


class EdgeMatchAlgoEval:
    def __init__(self, puzzle: Puzzle, edge_match_algorithms: List[EdgeMatchingAlgorithm]):
        self.gt: GroundTruth = GroundTruth(puzzle=puzzle)
        self.edge_match_algorithms: List[EdgeMatchingAlgorithm] = edge_match_algorithms
        self.puzzle: Puzzle = puzzle
        self.emms: List[EdgeMatchMatrix] = self.get_emms()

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
                                                            used_alg=edge_match_algorithm)
            emms.append(emm)
        return emms

    def calculate_overall_accuracy(self, emm: EdgeMatchMatrix) -> Dict[str, float]:
        print(f"Accuracy for {emm.used_alg.value}")
        df = self.get_df_from_emm(emm=emm)
        top1_count = 0
        top5_count = 0
        top10_count = 0

        total_rows = len(df) - self.gt.outer_edges_amount
        for row_label, row in df.iterrows():
            sorted_row = row.sort_values(ascending=False)
            top_1 = sorted_row.head(1).index.tolist()
            top_5 = sorted_row.head(5).index.tolist()
            top_10 = sorted_row.head(10).index.tolist()
            if self.gt.fit_edges.get(row_label) in top_1:
                top1_count += 1
            if self.gt.fit_edges.get(row_label) in top_5:
                top5_count += 1
            if self.gt.fit_edges.get(row_label) in top_10:
                top10_count += 1

        percent_in_top1 = (top1_count / total_rows) * 100
        percent_in_top5 = (top5_count / total_rows) * 100
        percent_in_top10 = (top10_count / total_rows) * 100
        return {
            'top1_count': top1_count,
            'top5_count': top5_count,
            'top10_count': top10_count,
            'total_rows': total_rows,
            'percent_in_top1': percent_in_top1,
            'percent_in_top5': percent_in_top5,
            'percent_in_top10': percent_in_top10
        }

    def get_composite_values(self, emms: List[EdgeMatchMatrix]) -> EdgeMatchMatrix:
        matrix = emms[0].matrix
        for emm in emms[1:]:
            matrix += emm.matrix
        matrix: NDArray[np.float64] = matrix / len(emms)
        composite_emm: EdgeMatchMatrix = copy(emms[0])
        composite_emm.matrix = matrix
        composite_emm.used_alg = EdgeMatchingAlgorithm.MOCK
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
            colors = ['red' if col == edge_to_highlight else 'blue' for col in columns]

            fig.add_trace(go.Bar(
                x=columns,
                y=values,
                visible=(i == 0),
                name=row_name,
                marker=dict(color=colors),
                hovertemplate="EdgeID: %{x}<br>Similarity: %{y:.2f}<extra></extra>"
            ))

        # Precompute annotation sets for each row
        annotations_by_row = []
        for _, (columns, values) in enumerate(data):
            annotations = []
            for j, (x, y) in enumerate(zip(columns, values)):
                annotations.append(dict(
                    x=j,
                    y=y + 0.02 if j % 2 == 0 else y - 0.02,
                    text=f'{y:.2f}',
                    showarrow=False,
                    font=dict(size=10),
                    yanchor='bottom' if j % 2 == 0 else 'top'
                ))
            annotations_by_row.append(annotations)

        # Create dropdown buttons
        dropdown_buttons = []
        for i, name in enumerate(row_names):
            visible = [j == i for j in range(len(row_names))]

            dropdown_buttons.append(dict(
                label=name,
                method='update',
                args=[
                    {'visible': visible},
                    {
                        'annotations': annotations_by_row[i],
                        'title': f'Histogram for {name}'
                    }
                ]
            ))

        # Final layout update
        fig.update_layout(
            updatemenus=[dict(
                active=0,
                buttons=dropdown_buttons,
                x=0.5,
                xanchor="center",
                y=1.15,
                yanchor="top"
            )],
            title=f'Histogram for {edge_match_matrix.used_alg.value}',
            xaxis_title='EdgeID',
            yaxis_title='Similarity',
            height=500,
            margin=dict(t=100),
            annotations=annotations_by_row[0]
        )

        fig.show()


if __name__ == '__main__':
    path_to_puzzle_json_other = "../sample_data/sample_01/puzzle-pieces-export.json"
    parsed_puzzle = get_parsed_puzzle(path_to_puzzle_json_other)
    GroundTruth(parsed_puzzle)
    edge_match_algorithms: List[EdgeMatchingAlgorithm] = [
        # EdgeMatchingAlgorithm.FRECHET,
        # EdgeMatchingAlgorithm.HAUSDORFF,
        EdgeMatchingAlgorithm.EDGEDISTANCE,
        # EdgeMatchingAlgorithm.NEAREST_NEIGHBOR,
        # EdgeMatchingAlgorithm.BITMAP,
        # EdgeMatchingAlgorithm.BITMAP_IMAGE,
    ]
    edge_eval: EdgeMatchAlgoEval = EdgeMatchAlgoEval(puzzle=parsed_puzzle, edge_match_algorithms=edge_match_algorithms)
    composite_emm: EdgeMatchMatrix = edge_eval.get_composite_values(edge_eval.emms)
    for emm in edge_eval.emms:
        edge_eval.plot_interactive_histogram(emm)
        print(edge_eval.calculate_overall_accuracy(emm))
