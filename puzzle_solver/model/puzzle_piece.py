from dataclasses import dataclass
import random
from .edge import Edge
from .point import Point


@dataclass
class PuzzlePiece:
    edges: list[Edge]
    id: str

    def rotate_random_amount(self) -> None:
        num = random.randint(0, 3)
        for _ in range(num):
            self.rotate_edges()

    def rotate_edges(self) -> None:
        self.edges[:] = self.edges[1:] + self.edges[:1]

    def normalize_edges(self) -> None:
        for edge in self.edges:
            edge.normalize()

    def get_points(self) -> list[Point]:
        return [point for edge in self.edges for point in edge.get_points()]

    def get_middle_point(self) -> Point:
        # from https://en.wikipedia.org/wiki/Line-line_intersection
        corner_1 = self.edges[0].get_points()[0]
        corner_2 = self.edges[2].get_points()[0]
        corner_3 = self.edges[0].get_points()[-1]
        corner_4 = self.edges[2].get_points()[-1]

        x1 = corner_1.x
        y1 = corner_1.y
        x2 = corner_2.x
        y2 = corner_2.y
        x3 = corner_3.x
        y3 = corner_3.y
        x4 = corner_4.x
        y4 = corner_4.y

        xp = float((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / float(
            (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        )
        yp = float((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / float(
            (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        )
        return Point(xp, yp)
