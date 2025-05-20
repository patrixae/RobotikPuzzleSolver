import json
from typing import Dict

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from numpy._typing import NDArray

from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher
from puzzle_solver.edge_matcher.composite_edge_matcher import EdgeMatchingAlgorithm
from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrix
from puzzle_solver.file_parser import get_puzzle as get_parsed_puzzle
from puzzle_solver.test_data import get_puzzle as get_test_data_puzzle
import plotly.graph_objects as go

from puzzle_solver.model import Edge, Puzzle
from puzzle_solver.file_parser import get_puzzle as get_parsed_puzzle


def convert_to_df(matrix: NDArray, index_by_id: Dict[str, int]) -> pd.DataFrame:
    name_by_index = {v: k for k, v in index_by_id.items()}
    df = pd.DataFrame(matrix)
    df.index = [name_by_index[i] for i in df.index]
    df.columns = [name_by_index[i] for i in df.columns]
    return df


def generate_new_edge_match_matrix_from_puzzle(puzzle: Puzzle) -> pd.DataFrame:
    edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.EUCLIDEAN], puzzle)
    edge_match_matrix = create_edge_match_matrix(edge_matcher.match, puzzle)
    matrix = edge_match_matrix.matrix
    index_by_id = edge_match_matrix.index_by_id
    return convert_to_df(matrix, index_by_id)


def load_edge_match_matrix(path_to_matrix_4csv: str = "", path_to_index_by_id: str = "") -> pd.DataFrame:
    path_to_matrix_csv = "../sample_data/bitmap_edge_match_matrix/edge_match_matrix_matrix.csv"
    path_to_index_by_id = '../sample_data/bitmap_edge_match_matrix/index_by_id.json'

    with open(path_to_index_by_id, 'r') as file:
        text_data = file.read()
    matrix = np.loadtxt(path_to_matrix_csv, delimiter=',')
    index_by_id = json.loads(text_data)
    return convert_to_df(matrix, index_by_id)


def visualise_edge_match(edge1: Edge, edge2: Edge) -> None:
    """
    Visualizes the comparison between two edges by plotting their point sets.
    :param edge1: The first edge to visualize.
    :param edge2: The second edge to visualize.
    :return:
    """
    # edge1.normalize()
    # edge2.normalize()
    x1, y1 = zip(*edge1.get_edge_coordinates())
    x2, y2 = zip(*edge2.get_edge_coordinates())

    plt.figure(figsize=(6, 6))
    plt.title(f"Comparison Edges {edge1.id} and {edge2.id}")
    plt.scatter(x1, y1, c="blue", label="Set 1")
    plt.scatter(x2, y2, c="red", label="Set 2")
    plt.legend()
    plt.gca().invert_yaxis()
    plt.grid(True)
    plt.savefig(f"ComparisonEdges{edge1.id}and{edge2.id}.png")


def plot_interactive_histogram(ddf):
    """
    Plots an interactive histogram for each row of the given DataFrame using Plotly.
    Dropdown allows selection of rows. Bars are annotated and have custom hover info.
    """
    data = []
    row_names = []
    for idx, row in ddf.iterrows():
        sorted_row = row.sort_values(ascending=False)
        row_names.append(idx)
        data.append((sorted_row.index.tolist(), sorted_row.values.tolist()))

    fig = go.Figure()

    # Add all traces (one for each row)
    for i, (columns, values) in enumerate(data):
        fig.add_trace(go.Bar(
            x=columns,
            y=values,
            visible=(i == 0),
            name=row_names[i],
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
        title=f'Histogram for {row_names[0]}',
        xaxis_title='EdgeID',
        yaxis_title='Similarity',
        height=500,
        margin=dict(t=100),
        annotations=annotations_by_row[0]
    )

    fig.show()

if __name__ == '__main__':

    path_to_puzzle_json = "../sample_data/sample_01/data.json"
    path_to_puzzle_json_other = "C:/Users/lamba/Documents/SMT 3/Robotik/loesung/sample_data/sample_01/data.json"
    # parsed_puzzle = get_parsed_puzzle(path_to_puzzle_json)
    parsed_puzzle = get_parsed_puzzle(path_to_puzzle_json_other)

    # generated_puzzle = get_test_data_puzzle(3, 3, 42)
    #generated_df = generate_new_edge_match_matrix_from_puzzle(parsed_puzzle)
    # plot_interactive_histogram(generated_df)
    # visualise_edge_match() # Während dem debuggen kann man so die edge matches visualisieren.
    #productive_data = load_edge_match_matrix()
    productive_data = generate_new_edge_match_matrix_from_puzzle(parsed_puzzle)

    plot_interactive_histogram(productive_data)
