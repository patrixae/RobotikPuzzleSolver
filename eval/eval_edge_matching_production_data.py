import json
from typing import Dict, List, Tuple
import matplotlib.pyplot as plot

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from numpy._typing import NDArray

from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher, instantiate
from puzzle_solver.edge_matcher.composite_edge_matcher import EdgeMatchingAlgorithm
from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrix, EdgeMatchMatrix
from puzzle_solver.file_parser import get_puzzle as get_parsed_puzzle
from puzzle_solver.test_data import get_puzzle as get_test_data_puzzle
import plotly.graph_objects as go

from puzzle_solver.model import Edge, Puzzle, edge
from puzzle_solver.file_parser import get_puzzle as get_parsed_puzzle


class GroundTruth:
    def __init__(self, puzzle: Puzzle):
        self.puzzle: Puzzle = puzzle
        self.fit_edges: Dict[Edge, Edge] = self.find_fitting_edges()

    def _parse_piece_id(self, piece_id):
        # Assumes format like p11 = row 1, column 1; max 9x9 grid
        if not piece_id.startswith("p") or len(piece_id) != 3:
            raise ValueError(f"Invalid piece id format: {piece_id}")
        row = int(piece_id[1])
        col = int(piece_id[2])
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

        matches = {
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

        all_matches = []
        for match in matches:
            all_matches += matches[match]

        all_matches_dict = {}
        for match in all_matches:
            all_matches_dict[match[0].id] = match[1].id
        return all_matches_dict


class EdgeMatchAlgoEval:
    def __init__(self, puzzle: Puzzle, edge_match_algorithms: List[EdgeMatchingAlgorithm]):
        self.gt: GroundTruth = GroundTruth(puzzle=puzzle)
        self.edge_match_algorithms = edge_match_algorithms
        self.puzzle: Puzzle = puzzle
        self.emms = self.get_emms()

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

    def calculate_overall_accuracy(self, emm: EdgeMatchMatrix):
        print(f"Accuracy for {emm.used_alg.value}")
        df = self.get_df_from_emm(emm=emm)
        top5_count = 0
        top10_count = 0
        total_rows = len(df)
        for row_label, row in df.iterrows():
            sorted_row = row.sort_values(ascending=False)
            top_5 = sorted_row.head(5).index.tolist()
            top_10 = sorted_row.head(10).index.tolist()

            # print(f"Row label: {row_label}")
            # print(f"Metadata: {self.gt.fit_edges.get(row_label)}")
            # print(f"Top 5 columns: {top_5}")
            # print(f"Top 10 columns: {top_10}")
            # print(f"Is '{self.gt.fit_edges.get(row_label)}' in top 5? {self.gt.fit_edges.get(row_label) in top_5}")
            # print(f"Is '{self.gt.fit_edges.get(row_label)}' in top 10? {self.gt.fit_edges.get(row_label) in top_10}")
            # print("---")
            if self.gt.fit_edges.get(row_label) in top_5:
                top5_count += 1
            if self.gt.fit_edges.get(row_label) in top_10:
                top10_count += 1

        percent_in_top5 = (top5_count / total_rows) * 100
        percent_in_top10 = (top10_count / total_rows) * 100
        return {
            'top5_count': top5_count,
            'top10_count': top10_count,
            'total_rows': total_rows,
            'percent_in_top5': percent_in_top5,
            'percent_in_top10': percent_in_top10
        }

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


def visualise_edge_match(top: Edge, right: Edge, bot: Edge, left: Edge) -> None:
    """
    Visualizes the comparison between two edges by plotting their point sets.
    :param left:
    :param bot:
    :param top: The first edge to visualize.
    :param right: The second edge to visualize.
    :return:
    """

    x1, y1 = zip(*top.get_edge_coordinates())
    x2, y2 = zip(*right.get_edge_coordinates())
    x3, y3 = zip(*bot.get_edge_coordinates())
    x4, y4 = zip(*left.get_edge_coordinates())
    # top_left = top.hough_vertices[0]
    # top_right= top.hough_vertices[1]
    # down_right= bot.hough_vertices[0]
    # down_left= bot.hough_vertices[1]
    top_left = left.hough_vertices[1]
    top_right= right.hough_vertices[0]
    down_right= right.hough_vertices[1]
    down_left= left.hough_vertices[0]

    plot.figure(figsize=(6, 6))
    plot.title(f"Comparison Edges {top.id} and {right.id}")
    plot.scatter(x1, y1, c="blue", label="Top")
    plot.scatter(x2, y2, c="red", label="Right")
    plot.scatter(x3, y3, c="green", label="Bottom")
    plot.scatter(x4, y4, c="yellow", label="Left")
    plot.scatter(top_left.x, top_left.y, c="pink", label="Top_left")
    plot.scatter(top_right.x, top_right.y, c="orange", label="Top_right")
    plot.scatter(down_left.x, down_left.y, c="black", label="Bottom_left")
    plot.scatter(down_right.x, down_right.y, c="magenta", label="Bottom_right")

    plot.legend()
    plot.gca().invert_yaxis()
    plot.grid(True)
    plot.savefig(f"{top.piece_id}.png")
    plot.close()

if __name__ == '__main__':
    path_to_puzzle_json_other = "../sample_data/sample_01/puzzle-pieces-export.json"
    parsed_puzzle = get_parsed_puzzle(path_to_puzzle_json_other)

    for puzzle_piece in parsed_puzzle.pieces:
        visualise_edge_match(top=puzzle_piece.top_edge, right=puzzle_piece.right_edge, bot=puzzle_piece.bottom_edge,
                             left=puzzle_piece.left_edge)

    edge_match_algorithms: List[EdgeMatchingAlgorithm] = [
        # EdgeMatchingAlgorithm.EDGEDISTANCE,
        # EdgeMatchingAlgorithm.FRECHET,
        # EdgeMatchingAlgorithm.HAUSDORFF,
        # EdgeMatchingAlgorithm.NEAREST_NEIGHBOR,
        EdgeMatchingAlgorithm.BITMAP_IMAGE,
        EdgeMatchingAlgorithm.BITMAP,

    ]
    edge_eval: EdgeMatchAlgoEval = EdgeMatchAlgoEval(puzzle=parsed_puzzle, edge_match_algorithms=edge_match_algorithms)
    # for emm in edge_eval.emms:
    #    edge_eval.plot_interactive_histogram(emm)
    for emm in edge_eval.emms:
        print(edge_eval.calculate_overall_accuracy(emm))
