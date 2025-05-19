import json
from typing import Any
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge, Point


def get_point(raw_point: dict[str, Any]) -> Point:  # type: ignore
    return Point(
        x=raw_point["x"],
        y=raw_point["y"],
    )


def get_edge(
    raw_edge: dict[str, Any], edge_num: int, puzzle_id: str, _corners: Any  # noqa: F811
) -> Edge:  # type: ignore
    return Edge(
        points=[get_point(raw_point) for raw_point in raw_edge["control_points"]],
        id_=f"puz_{puzzle_id}_edge_{edge_num}",
    )


def get_piece(raw_piece: dict[str, Any]) -> PuzzlePiece:  # type: ignore
    vertices = [Point(x=vertex["x"], y=vertex["y"]) for vertex in raw_piece["geometry"]["vertices"]]
    vertices.reverse()
    contour = raw_piece["geometry"]["contour"]
    contour.reverse()

    return PuzzlePiece(
        id=raw_piece["id"],
        edges=[
            get_edge(
                raw_edge=raw_edge, edge_num=count, puzzle_id=raw_piece["id"], _corners=vertices
            )
            for count, raw_edge in enumerate(contour)
        ],
        image_path=raw_piece["texture_path"],
        vertices=vertices,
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
