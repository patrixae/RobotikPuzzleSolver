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
    def visualise_edge_match(edge1: Edge, edge2: Edge) -> None:
        """
        Visualizes the comparison between two edges by plotting their point sets.
        :param edge1: The first edge to visualize.
        :param edge2: The second edge to visualize.
        :return:
        """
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
