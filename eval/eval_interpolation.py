from pathlib import Path

from matplotlib import pyplot as plt
import numpy as np
from puzzle_solver.file_parser import get_puzzle as get_parsed_puzzle
from puzzle_solver.model.edge import Edge


if __name__ == "__main__":
    path_to_puzzle_json_other = f"{Path(__file__).parent}/../sample_data/sample_01/data.json"
    parsed_puzzle = get_parsed_puzzle(path_to_puzzle_json_other)
    puzzle = parsed_puzzle.get_normalize()
    edge = puzzle.get_edges()[18]
    print(len(edge.get_points()))
    count = Edge.get_interpolating_point_count([edge])
    print(count)
    interpolated = edge.get_edge_with_spatially_equidistant_points(count)
    print(len(interpolated.get_points()))
    min_dist_idx = np.argmin(edge.segment_lengths)
    x = [point.x for point in edge.points]
    y = [point.y for point in edge.points]

    x_dense = [point.x for point in interpolated.points]
    y_dense = [point.y for point in interpolated.points]

    plt.figure(figsize=(8, 5))
    plt.scatter(x, y, color='red', label='Original Points')
    plt.plot(x, y, label='Original Line', color='blue')
    # plt.plot(x[min_dist_idx:min_dist_idx+2], y[min_dist_idx:min_dist_idx+2], color="red", linewidth=3)

    plt.scatter(x_dense, y_dense, color='cyan', s=30, label='Interpolated Points')
    plt.plot(x_dense, y_dense, label='Interpolated Line', color='magenta')

    plt.title("Linear Interpolation Visualization")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.legend()
    plt.grid(True)
    plt.savefig("data/interpolation_plot.png", dpi=300)
    plt.show()