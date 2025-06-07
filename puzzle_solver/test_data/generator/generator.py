import random
from copy import deepcopy
from typing import Callable
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.model.point import Point
from puzzle_solver.model.edge import Edge
from puzzle_solver.model.puzzle_piece import PuzzlePiece
from .edge_generator import generate_edge_between, generate_straight_edge_between

PUZZLE_WIDTH = 10
PUZZLE_HEIGHT = 8


class Generator:
    def __init__(self, rows: int, cols: int, noise: Callable[[], float]=lambda:0) -> None:
        self.rows = rows
        self.cols = cols
        self.noise = noise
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
            edges = [
                Edge(
                    [Point(point.x, -point.y) for point in edge.points],
                    edge.id,
                    piece_id=piece.id,
                )
                for edge in piece.edges
            ]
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
        for edge in result_edges:
            edge.id = str(self.current_edge_id)
            self.current_edge_id += 1
            for point in edge:
                point.x += self.noise()
                point.y += self.noise()

        return PuzzlePiece(edges=result_edges, id=str(number), vertices=[])


def random_boolean() -> bool:
    return random.random() < 0.5
