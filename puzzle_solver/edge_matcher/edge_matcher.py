from abc import ABC, abstractmethod
from typing import List, Tuple

from matplotlib import pyplot as plt

from puzzle_solver.model.edge import Edge


class EdgeMatcher(ABC):
    @abstractmethod
    def match(self, edge1: Edge, edge2: Edge) -> float:
        pass

    @abstractmethod
    def straight_edge(self) -> Edge:
        pass

    @staticmethod
    def get_point_coordinates_for(edge: Edge) -> List[Tuple[float, float]]:
        """
        Extracts a list of (x, y) coordinate tuples from an edge.
        :param edge: The edge from which to extract points.
        :return:
        """
        return [(point.x, point.y) for point in edge.get_points()]

    @staticmethod
    def visualise_edge_match(edge1: Edge, edge2: Edge) -> None:
        """
        Visualizes the comparison between two edges by plotting their point sets.
        :param edge1: The first edge to visualize.
        :param edge2: The second edge to visualize.
        :return:
        """
        points1 = [(point.x, point.y) for point in edge1.get_points()]
        points2 = [(point.x, point.y) for point in edge2.get_points()]

        x1, y1 = zip(*points1)
        x2, y2 = zip(*points2)

        plt.figure(figsize=(6, 6))
        plt.title(f"Comparison Edges {edge1.id} and {edge2.id}")
        plt.scatter(x1, y1, c="blue", label="Set 1")
        plt.scatter(x2, y2, c="red", label="Set 2")
        plt.legend()
        plt.gca().invert_yaxis()
        plt.grid(True)
        plt.savefig(f"ComparisonEdges{edge1.id}and{edge2.id}.png")
