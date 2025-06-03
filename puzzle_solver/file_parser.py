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


def get_piece(raw_piece: dict[str, Any]) -> PuzzlePiece:  # type: ignore
    # Todo: Wont work with more then 2 identifiers
    piece_id = raw_piece["texture_path"].split("/")[-1][:-4]
    hough_vertices = [
        Point(x=vertex["x"], y=vertex["y"]) for vertex in raw_piece["geometry"]["vertices"]
    ]
    image_path = f"{Path(__file__).parent}/../sample_data/puzzle_104/textures/{piece_id}.png"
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
#Mit Backgorund
#{'top1_count': 187, 'top5_count': 230, 'top10_count': 276, 'total_rows': 374, 'percent_in_top1': 50.0, 'percent_in_top2': 54.54545454545454, 'percent_in_top3': 58.02139037433155, 'percent_in_top5': 61.49732620320856, 'percent_in_top10': 73.79679144385027}
#Ohne hintergund
#{'top1_count': 150, 'top5_count': 221, 'top10_count': 256, 'total_rows': 374, 'percent_in_top1': 40.106951871657756, 'percent_in_top2': 50.26737967914438, 'percent_in_top3': 55.080213903743314, 'percent_in_top5': 59.09090909090909, 'percent_in_top10': 68.44919786096256}



def get_puzzle(file: str) -> Puzzle:
    with open(file, encoding="utf-8") as f:
        raw = json.load(f)

        pieces: list[PuzzlePiece] = []
        for raw_piece in raw:
            pieces.append(get_piece(raw_piece))
            pieces[-1].rotate_point_lists()

        return Puzzle(pieces)


def get_sample_1() -> Puzzle:
    return get_puzzle("sample_data/sample_01/data.json")
