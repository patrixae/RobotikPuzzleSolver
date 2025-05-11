import json
from typing import Any, Dict
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge, Point


def get_point(raw_point: dict[str, Any]) -> Point:  # type: ignore
    return Point(
        x=raw_point["x"],
        y=raw_point["y"],
    )


def get_edge(raw_edge: dict[str, Any], edge_num: int, puzzle_id: str,
             corners: Any) -> Edge:  # type: ignore
    points = [get_point(raw_point) for raw_point in raw_edge["control_points"]]
    start_point = Point(corners[edge_num]["x"], corners[edge_num]["y"])
    end_point = Point(corners[(edge_num + 1) % 4]["x"], corners[(edge_num + 1) % 4]["y"])
    # points = [start_point] + points + [end_point]
    points = [start_point, *points, end_point] if edge_num <= 1 else [end_point, *points, start_point]
    return Edge(
        points=points,
        id_=f"puz_{puzzle_id}_edge_{edge_num}",
    )


def get_piece(raw_piece: dict[str, Any]) -> PuzzlePiece:  # type: ignore
    vertices = [Point(x=vertex["x"], y=vertex["y"]) for vertex in raw_piece["geometry"]["vertices"]]
    vertices.reverse()
    contour = raw_piece["geometry"]["contour"]
    corners = raw_piece["geometry"]["vertices"]

    contour.reverse()

    return PuzzlePiece(
        id=raw_piece["texture_path"][-7:-4],
        edges=[get_edge(raw_edge) for raw_edge in raw_piece["geometry"]["contour"]],
        vertices=vertices,
        _middle_point=get_point(raw_piece["geometry"]["centroid"]),
        image_path=raw_piece["texture_path"],
        vertices=vertices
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
