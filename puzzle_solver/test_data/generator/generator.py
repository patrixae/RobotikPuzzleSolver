import math
import random
from copy import deepcopy
from typing import List
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.model.point import Point
from puzzle_solver.model.edge import Edge, EdgeType
from puzzle_solver.model.puzzle_piece import PuzzlePiece
from .edge_generator import generate_edge_between, generate_straight_edge_between

PUZZLE_WIDTH = 10
PUZZLE_HEIGHT = 8


class Generator:
    def __init__(self, rows: int, cols: int) -> None:
        self.rows = rows
        self.cols = cols
        self.current_edge_id = 0

    def generate(self) -> Puzzle:
        corners = self.generate_corners()
        edges_h = self.generate_horizontal_edges(corners)
        edges_v = self.generate_vertical_edges(corners)
        pieces = self.generate_puzzle_pieces(edges_h, edges_v)
        pieces = self.flip_y(pieces)
        return Puzzle(pieces)

    @staticmethod
    def flip_y(pieces: list[PuzzlePiece]) -> list[PuzzlePiece]:
        new_pieces: list[PuzzlePiece] = []
        for piece in pieces:
            edges: List[Edge] = []
            for edge in piece.edges:
                new_edge = Edge(
                    [Point(point.x, -point.y) for point in edge.points],
                    edge.id,
                    piece_id=piece.id,
                )
                new_edge.type = edge.type
                edges.append(new_edge)
            edges[1].points = list(reversed(edges[1].points))
            edges[3].points = list(reversed(edges[3].points))
            new_pieces.append(PuzzlePiece(edges, piece.id))
        return new_pieces

    def __generate_corner(self, row_nr: int, col_nr: int) -> Point:
        x: float = col_nr * PUZZLE_WIDTH
        y: float = row_nr * PUZZLE_HEIGHT

        if row_nr not in (0, self.rows):
            y += (random.random() - 0.5) * PUZZLE_HEIGHT * 0.4

        if col_nr not in (0, self.cols):
            x += (random.random() - 0.5) * PUZZLE_WIDTH * 0.4

        return Point(x, y)

    def generate_corners(self) -> list[list[Point]]:
        corners: list[list[Point]] = []
        for i in range(self.rows + 1):
            row: list[Point] = []
            for j in range(self.cols + 1):
                row.append(self.__generate_corner(i, j))
            corners.append(row)
        return corners

    def generate_horizontal_edges(self, corners: list[list[Point]]) -> list[list[Edge]]:
        edges_h: list[list[Edge]] = []
        for row_nr, row in enumerate(corners):
            edges_row: list[Edge] = []
            for i in range(1, len(row)):
                start_p = row[i - 1]
                end_p = row[i]
                if row_nr in (0, len(corners) - 1):
                    edges_row.append(
                        generate_straight_edge_between(start_p, end_p, "to_be_assigned")
                    )
                else:
                    edges_row.append(
                        generate_edge_between(start_p, end_p, "to_be_assigned", random_boolean())
                    )
            edges_h.append(edges_row)
        return edges_h

    def generate_vertical_edges(self, corners: list[list[Point]]) -> list[list[Edge]]:
        edges_v: list[list[Edge]] = []
        for row_nr in range(1, len(corners)):
            edges_row: list[Edge] = []
            for col_nr in range(0, len(corners[row_nr])):
                start_p = corners[row_nr - 1][col_nr]
                end_p = corners[row_nr][col_nr]
                if col_nr in (0, len(corners[row_nr]) - 1):
                    edges_row.append(
                        generate_straight_edge_between(start_p, end_p, "to_be_assigned")
                    )
                else:
                    edges_row.append(
                        generate_edge_between(start_p, end_p, "to_be_assigned", random_boolean())
                    )
            edges_v.append(edges_row)
        return edges_v

    def generate_puzzle_pieces(
        self, edges_h: list[list[Edge]], edges_v: list[list[Edge]]
    ) -> list[PuzzlePiece]:
        return [
            self.generate_puzzle_piece(i, edges_h, edges_v) for i in range(self.rows * self.cols)
        ]

    def generate_puzzle_piece(
        self, number: int, edges_h: list[list[Edge]], edges_v: list[list[Edge]]
    ) -> PuzzlePiece:
        """0 indexed starting at 0,0"""
        row = number // self.cols
        col = number % self.cols

        result_edges: list[Edge] = []
        result_edges.append(deepcopy(edges_h[row + 1][col]))
        result_edges.append(deepcopy(edges_v[row][col + 1]))
        result_edges.append(deepcopy(edges_h[row][col]))
        result_edges.append(deepcopy(edges_v[row][col]))
        piece_center = get_center_of_points(*[edge.points for edge in result_edges])
        for edge in result_edges:
            edge.id = str(self.current_edge_id)
            self.current_edge_id += 1
            edge.type = calculate_edge_type(edge.points, piece_center)

        return PuzzlePiece(edges=result_edges, id=str(number), vertices=[])


def random_boolean() -> bool:
    return random.random() < 0.5


def get_center_of_points(*point_lists: List[Point]) -> Point:
    """Calculate the average center point of all points from any number of point lists."""
    total_x = 0.0
    total_y = 0.0
    count = 0

    for sublist in point_lists:
        for point in sublist:
            total_x += point.x
            total_y += point.y
            count += 1

    if count == 0:
        raise ValueError("No points provided")

    return Point(total_x / count, total_y / count)


def calculate_edge_type(points: List[Point], piece_center: Point) -> EdgeType:
    """Determine type based on deviation from line with adaptive tolerance"""
    if len(points) < 2:
        return EdgeType.OUTER

    start = points[0]
    end = points[-1]

    dx = end.x - start.x
    dy = end.y - start.y
    straight_length = math.hypot(dx, dy)

    # Short circuit for very short edges
    if straight_length < 1e-6 or len(points) < 3:
        return EdgeType.OUTER

    # Calculate maximum deviation from straight line
    max_deviation = 0.0
    total_deviation = 0.0
    point_with_max_deviation = start

    for p in points[1:-1]:  # Skip endpoints
        # Calculate perpendicular distance from line
        signed_deviation = (dy * (p.x - start.x) - dx * (p.y - start.y)) / straight_length

        abs_deviation = abs(signed_deviation)
        if abs_deviation > max_deviation:
            max_deviation = abs_deviation
            point_with_max_deviation = p
        total_deviation += signed_deviation

    # Adaptive tolerance based on edge length (5% of length)
    tolerance = straight_length * 0.05

    # Classification logic
    if max_deviation < tolerance:
        return EdgeType.OUTER
    # if total_deviation > 0:
    if piece_center.is_on_same_side(point_with_max_deviation, start, end):
        return EdgeType.FEMALE
    return EdgeType.MALE
