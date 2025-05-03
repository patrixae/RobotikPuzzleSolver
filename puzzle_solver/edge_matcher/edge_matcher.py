from abc import ABC, abstractmethod
<<<<<<< HEAD
from model.edge import Edge
=======

from puzzle_solver.model.edge import Edge
>>>>>>> origin/main


class EdgeMatcher(ABC):
    @abstractmethod
    def match(self, edge1: Edge, edge2: Edge) -> float:
        pass

    @abstractmethod
    def straight_edge(self) -> Edge:
        pass
