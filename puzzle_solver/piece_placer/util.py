from puzzle_solver.model.puzzle_piece import PuzzlePiece
from puzzle_solver.piece_placer.placed_piece import PlacedPiece


def shift_puzzle(placed_pieces: dict[str, PlacedPiece], height: float) -> None:
    for (key, piece) in placed_pieces.items():
        piece.y += height


def calculation_dimension(
    solved_puzzle: list[list[PuzzlePiece]], placed_pieces: dict[str, PlacedPiece]
) -> tuple[float, float]:
    lb_corner = solved_puzzle[0][0]
    rb_corner = solved_puzzle[0][-1]
    lu_corner = solved_puzzle[-1][0]
    ru_corner = solved_puzzle[-1][-1]

    width = (
        (lb_corner.get_middle_point().x - lb_corner.lower_left_corner.x)
        + (placed_pieces[rb_corner.id].x - placed_pieces[lb_corner.id].x)
        + (rb_corner.lower_right_corner.x - rb_corner.get_middle_point().x)
    )

    width = max(
        width,
        (
            (lu_corner.get_middle_point().x - lu_corner.upper_left_corner.x)
            + (placed_pieces[ru_corner.id].x - placed_pieces[lu_corner.id].x)
            + (ru_corner.upper_right_corner.x - ru_corner.get_middle_point().x)
        ),
    )

    height = (
        (lb_corner.lower_left_corner.y - lb_corner.get_middle_point().y)
        + (placed_pieces[lu_corner.id].y - placed_pieces[lb_corner.id].y)
        + (lu_corner.get_middle_point().y - lu_corner.upper_left_corner.y)
    )

    height = max(
        height,
        (
            (rb_corner.lower_left_corner.y - rb_corner.get_middle_point().y)
            + (placed_pieces[ru_corner.id].y - placed_pieces[rb_corner.id].y)
            + (ru_corner.get_middle_point().y - ru_corner.upper_left_corner.y)
        ),
    )
    return width, height
