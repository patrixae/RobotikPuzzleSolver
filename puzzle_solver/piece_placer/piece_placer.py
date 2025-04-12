from puzzle_solver.model import PuzzlePiece, Point


def generate_piece_positions(
    original_puzzle: list[PuzzlePiece], solved_puzzle: list[list[tuple[PuzzlePiece, float]]]
) -> dict[str, tuple[float, float, float]]:
    """
    param:
    solved_puzzle: matrix of tuple of puzzle pieces and rotation in rad.
    The Edges in the Puzzle piece need to be already correctly rotated.
    The list of Edges also needs to have the top edge first followed by the rest in clockwise order

    Returns a dictionary of tuples having the following components: x, y, rot
    The key of the dictionary is the piece id
    x and y are the coordinates of the piece
    rot is the rotation of the original piece in rad
    """
    piece_to_middle: dict[PuzzlePiece, Point] = {i: i.get_middle_point() for i in original_puzzle}
    result: dict[PuzzlePiece, tuple[Point, float]] = {}

    width = len(solved_puzzle)
    height = len(solved_puzzle[0])
    for i in range(0, width):
        for j in range(height - 1, -1, -1):
            puzzle_piece = solved_puzzle[i][j][0]
            rotation = solved_puzzle[i][j][1]
            middle_point = piece_to_middle[puzzle_piece]
            if i == 0 and j == height - 1:  # first piece
                left_lower_corner = puzzle_piece.edges[-1].points[0]
                result[puzzle_piece] = (
                    Point(
                        middle_point.x - left_lower_corner.x, middle_point.y - left_lower_corner.y
                    ),
                    rotation,
                )
            else:
                if i == 0:  # there is only a reference piece on the bottom
                    # implicated: j != height - 1
                    own_corner = puzzle_piece.edges[2].points[0]
                    reference_piece = solved_puzzle[i][j - 1][0]
                    reference_corner = reference_piece.edges[0].points[-1]

                else:  # the is at least the reference piece on the left
                    # implicated: i != 0
                    own_corner = puzzle_piece.edges[-1].points[0]
                    reference_piece = solved_puzzle[i - 1][j][0]
                    reference_corner = reference_piece.edges[1].points[-1]

                reference_middle_point = reference_piece.get_middle_point()
                result[puzzle_piece] = (
                    Point(
                        result[reference_piece][0].x
                        + (reference_corner.x - reference_middle_point.x)
                        + (middle_point.x - own_corner.x),
                        result[reference_piece][0].y
                        + (reference_corner.y - reference_middle_point.y)
                        + (middle_point.y - own_corner.y),
                    ),
                    rotation,
                )

    # fix the possible rotation of the whole puzzle
    bottom_right_piece = solved_puzzle[-1][-1][0]
    corner_point = bottom_right_piece.edges[1].points[-1]
    middle_point = bottom_right_piece.get_middle_point()
    offset_angle = Point(0, 0).get_angle(
        Point(
            result[bottom_right_piece][0].x + (corner_point.x - middle_point.x),
            result[bottom_right_piece][0].y + (corner_point.y - middle_point.y),
        )
    )

    # Can't overwrite tuple values, so need to replace tuple itself
    # pylint: disable=consider-using-dict-items
    for key in result:
        (point, angle) = result[key]
        point.rotate_point(corner_point, offset_angle)
        angle += offset_angle
        result[key] = (point, angle)

    return {i.id: (j[0].x, j[0].y, j[1]) for (i, j) in result.items()}
