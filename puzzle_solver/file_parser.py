import json
from typing import Any
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge, Point


def get_point(raw_point: dict[str, Any]) -> Point:  # type: ignore
    return Point(
        x=raw_point["x"],
        y=raw_point["y"],
    )


def get_edge(raw_edge: dict[str, Any], piece_id: str) -> Edge:  # type: ignore
    return Edge(
        points=[get_point(raw_point) for raw_point in raw_edge["control_points"]],
        id_=f"{piece_id}_{raw_edge["edge_id"]}",
    )


def get_piece(raw_piece: dict[str, Any]) -> PuzzlePiece:  # type: ignore
    piece_id = raw_piece["texture_path"][-7:-4]
    return PuzzlePiece(
        piece_id=piece_id,
        edges=[get_edge(raw_edge, piece_id) for raw_edge in raw_piece["geometry"]["contour"]],
        middle_point=get_point(raw_piece["geometry"]["centroid"]),
        image_path=raw_piece["texture_path"],
        vertices=[
            get_point(raw_vertice) for raw_vertice in raw_piece["geometry"]["hough_vertices"]
        ],
    )


def get_puzzle(file: str) -> Puzzle:
    with open(file, encoding="utf-8") as f:
        raw = json.load(f)

    pieces: list[PuzzlePiece] = []
    for raw_piece in raw:
        pieces.append(get_piece(raw_piece))
        pieces[-1].rotate_point_lists()

    return Puzzle(pieces)


def get_sample_1() -> Puzzle:
    return get_puzzle("sample_data/sample_01/puzzle-pieces-export.json")
