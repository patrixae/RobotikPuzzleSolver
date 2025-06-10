import json
from pathlib import Path
from typing import Any, List

import cv2

from puzzle_solver.model import Puzzle, PuzzlePiece, Edge, Point


def get_point(raw_point: dict[str, Any]) -> Point:  # type: ignore
    return Point(
        x=raw_point["x"],
        y=raw_point["y"],
    )


def get_hough_points(edge_id: str, hough_vertices: List[Point]) -> List[Point]:
    if edge_id == "edge_top":
        return [hough_vertices[0], hough_vertices[1]]
    if edge_id == "edge_right":
        return [hough_vertices[1], hough_vertices[2]]
    if edge_id == "edge_bottom":
        return [hough_vertices[2], hough_vertices[3]]
    if edge_id == "edge_left":
        return [hough_vertices[3], hough_vertices[0]]

    raise ValueError(f"Not a valid edge id {edge_id}")


def get_edge(raw_edge: dict[str, Any], piece_id: str, hough_vertices: List[Point]) -> Edge:
    edge = Edge(
        hough_vertices=get_hough_points(raw_edge["edge_id"], hough_vertices=hough_vertices),
        points=[get_point(raw_point) for raw_point in raw_edge["control_points"]],
        id_=f"{piece_id}_{raw_edge['edge_id']}",
        piece_id=piece_id,
    )
    edge.normalize()
    return edge


def get_piece(
    raw_piece: dict[str, Any], textures_path: str = "sample_01/textures/"
) -> PuzzlePiece:  # type: ignore
    piece_id = raw_piece["texture_path"].split("/")[-1][:-4]
    hough_vertices = [
        Point(x=vertex["x"], y=vertex["y"]) for vertex in raw_piece["geometry"]["vertices"]
    ]
    image_path = f"{Path(__file__).parent}/../sample_data/{textures_path}{piece_id}.png"
    img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)  # pylint: disable=no-member
    return PuzzlePiece(
        id=piece_id,
        edges=[
            get_edge(raw_edge, piece_id, hough_vertices)
            for raw_edge in raw_piece["geometry"]["contour"]
        ],
        vertices=hough_vertices,
        _middle_point=get_point(raw_piece["geometry"]["centroid"]),
        image_data=img,
    )


def get_puzzle(file: str, textures_path: str = "sample_01/textures/") -> Puzzle:
    with open(file, encoding="utf-8") as f:
        raw = json.load(f)

        pieces: list[PuzzlePiece] = []
        for raw_piece in raw:
            pieces.append(get_piece(raw_piece, textures_path=textures_path))
            pieces[-1].rotate_point_lists()

        return Puzzle(pieces)


def get_sample_1() -> Puzzle:
    return get_puzzle(
        f"{Path(__file__).parent}/../sample_data/sample_01/data.json",
        textures_path="sample_01/textures/",
    )


def get_puzzle_104() -> Puzzle:
    return get_puzzle(
        f"{Path(__file__).parent}/../sample_data/puzzle_104/data.json",
        textures_path="puzzle_104/textures_bg/",
    )
