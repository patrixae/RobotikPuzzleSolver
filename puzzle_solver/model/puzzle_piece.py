import math
from dataclasses import dataclass
from typing import Iterator, Literal
import random

from puzzle_solver.model.edge_index import EdgeIndex, to_edge_index
from .edge import Edge
from .point import Point

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

@dataclass
class PuzzlePiece:
    edges: list[Edge]
    id: str
    image_path: str = ""
    _rotation: Literal[0, 1, 2, 3] = 0
    _middle_point: Point | None = None

    @property
    def rotation(self) -> int:
        return self._rotation

    @property
    def top_edge(self) -> Edge:
        return self.edges[0]

    @property
    def right_edge(self) -> Edge:
        return self.edges[1]

    @property
    def bottom_edge(self) -> Edge:
        return self.edges[2]

    @property
    def left_edge(self) -> Edge:
        return self.edges[3]

    def get_rotation_in_rad(self) -> float:
        return math.radians(90 * self._rotation)

    def rotate_random_amount(self) -> None:
        self.rotate_n_times(random.randint(0, 3))

    def rotate_n_times(self, num: int) -> None:
        for _ in range(num):
            self.rotate_edges()

    def rotate_edges(self) -> None:
        self._rotation = (self._rotation + 1) % 4  # type: ignore
        self.edges[:] = self.edges[-1:] + self.edges[:-1]

    def normalize_edges(self) -> None:
        for edge in self.edges:
            edge.normalize()

    def get_points(self) -> list[Point]:
        return [point for edge in self.edges for point in edge.get_points()]

    def get_edges_by_index(self) -> list[tuple[EdgeIndex, Edge]]:
        return [(to_edge_index(i), edge) for i, edge in enumerate(self.edges)]

    def get_edge_ids(self) -> list[str]:
        return [it.id for it in self.edges]

    def get_middle_point(self) -> Point:
        if self._middle_point:
            return self._middle_point
        # from https://en.wikipedia.org/wiki/Line-line_intersection
        corner_1 = self.edges[0].get_points()[0]
        corner_2 = self.edges[2].get_points()[-1]
        corner_3 = self.edges[0].get_points()[-1]
        corner_4 = self.edges[2].get_points()[0]

        x1 = corner_1.x
        y1 = corner_1.y
        x2 = corner_2.x
        y2 = corner_2.y
        x3 = corner_3.x
        y3 = corner_3.y
        x4 = corner_4.x
        y4 = corner_4.y

        interim_1 = x1 * y2 - y1 * x2
        interim_2 = x3 * y4 - y3 * x4
        denominator = float((x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4))

        xp = float(interim_1 * (x3 - x4) - (x1 - x2) * interim_2) / denominator
        yp = float(interim_1 * (y3 - y4) - (y1 - y2) * interim_2) / denominator
        self._middle_point = Point(xp, yp)
        return self._middle_point

    def rotate_point_lists(self) -> None:
        """
        Used to change the points on the edges from clockwise to left to right or top to bottom.
        This needs to be called right after creating the Object if needed.
        """
        self.edges[2].points = list(reversed(self.edges[2].points))
        self.edges[3].points = list(reversed(self.edges[3].points))

    def __iter__(self) -> Iterator[Edge]:
        yield from self.edges

    def __str__(self) -> str:
        return self.id

    def __repr__(self) -> str:
        return str(self)

    def __hash__(self) -> int:
        return hash(self.id)

    def draw(
        self,
        ax: plt.Axes | None = None,
        *,
        face_color: str = "#d0d8ff",
        edge_color: str = "k",
        linewidth: float = 1.5,
        draw_points: bool = False,
    ) -> plt.Axes:
        """
        Draw the puzzle piece with its current rotation.

        Parameters
        ----------
        ax : matplotlib.axes.Axes, optional
                Axes to draw on.  If *None*, a new figure/axes is created.
            face_color : str
                Fill colour of the piece.
            edge_color : str
                Colour of the outline.
            linewidth : float
                Width of the outline.
            draw_points : bool, default False
            If True, show the individual points along each edge (useful for debugging).

        Returns
        -------
        matplotlib.axes.Axes
            The axes the piece was drawn on.
        """
        # ensure we have an axes object
        own_fig = ax is None
        if ax is None:
            fig, ax = plt.subplots()
        # ------------------------------------------------------------------
        # build an ordered outline (avoids duplicating a corner twice)
        outline: list[tuple[float, float]] = []
        for edge in self.edges:
            pts = [(p.x, p.y) for p in edge.get_points()]
            if outline and pts[0] == outline[-1]:
                pts = pts[1:]                # drop duplicate corner
            outline.extend(pts)
        # ------------------------------------------------------------------
        # add the polygon patch
        poly = Polygon(outline, closed=True,
                       facecolor=face_color,
                       edgecolor=edge_color,
                       linewidth=linewidth)
        ax.add_patch(poly)

        # optional: show control points
        if draw_points:
            xs, ys = zip(*outline)
            ax.plot(xs, ys, ".", markersize=4, color=edge_color)

        # tidy-up axes
        ax.set_aspect("equal")
        ax.autoscale_view()
        ax.axis("off")           # remove ticks & frame for a cleaner look

        if own_fig:              # only show if we created the figure
            plt.show()

        return ax