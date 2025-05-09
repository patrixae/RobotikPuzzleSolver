import json
from typing import Any, Dict
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge, Point


def get_point(raw_point: dict[str, Any]) -> Point:  # type: ignore
    return Point(
        x=raw_point["x"],
        y=raw_point["y"],
    )


def get_edge(raw_edge: dict[str, Any]) -> Edge:  # type: ignore
    return Edge(
        points=[get_point(raw_point) for raw_point in raw_edge["control_points"]],
        id_=raw_edge["edge_id"],
    )


def get_piece(raw_piece: dict[str, Any]) -> PuzzlePiece:  # type: ignore
    vertices = [Point(x=vertex["x"], y=vertex["y"]) for vertex in raw_piece["geometry"]["vertices"]]
    vertices.reverse()
    return PuzzlePiece(
        id=raw_piece["id"],
        edges=[get_edge(raw_edge) for raw_edge in raw_piece["geometry"]["contour"]],
        vertices=vertices,
        image_path=raw_piece["texture_path"],
    )


def get_puzzle(file: str) -> Puzzle:
    with open(file, encoding="utf-8") as f:
        raw = json.load(f)

    pieces: list[PuzzlePiece] = []
    for raw_piece in raw:
        puzzle_piece = get_piece(raw_piece)
        for edge in puzzle_piece.edges:
            edge.puzzle_piece = puzzle_piece
        pieces.append(puzzle_piece)

    return Puzzle(pieces)


def get_sample_1() -> Puzzle:
    return get_puzzle("../sample_data/sample_01/data.json")


if __name__ == '__main__':
    puzzle = get_sample_1()
    puzzle