import copy
from copy import deepcopy

from puzzle_solver.model import PuzzlePiece, Point, Puzzle
from puzzle_solver.piece_placer.placed_piece import PlacedPiece


class PiecePlacer:

    def __init__(self, original_puzzle: Puzzle, shift_between_pieces: float = 10):
        self.shift_between_pieces = shift_between_pieces
        self.original_puzzle = deepcopy(original_puzzle)
        self.piece_to_middle: dict[PuzzlePiece, Point] = {
            i: i.get_middle_point() for i in original_puzzle
        }
        self.result: dict[str, tuple[Point, float]] = {}
        self.width: float = -1.0
        self.height: float = -1.0

    @staticmethod
    def get_rotation(
        point_1_1: Point, point_1_2: Point, point_2_1: Point, point_2_2: Point
    ) -> float:
        shifted_point_2_2 = point_2_2 - (point_2_1 - point_1_1)
        return point_1_1.get_angle(point_1_2) - point_1_1.get_angle(shifted_point_2_2)

    def shift_puzzle(self) -> None:
        shift_point = Point(0, -self.height)
        # Can't overwrite tuple values, so need to replace tuple itself
        # pylint: disable=consider-using-dict-items
        for key in self.result:
            (point, angle) = self.result[key]
            self.result[key] = (point - shift_point, angle)

    def calculation_dimension(self, solved_puzzle: list[list[PuzzlePiece]]) -> None:
        lb_corner = solved_puzzle[0][0]
        rb_corner = solved_puzzle[0][-1]
        lu_corner = solved_puzzle[-1][0]
        ru_corner = solved_puzzle[-1][-1]

        self.width = (
            (lb_corner.get_middle_point().x - lb_corner.lower_left_corner.x)
            + (self.result[rb_corner.id][0].x - self.result[lb_corner.id][0].x)
            + (rb_corner.lower_right_corner.x - rb_corner.get_middle_point().x)
        )

        self.width = max(
            self.width,
            (
                (lu_corner.get_middle_point().x - lu_corner.upper_left_corner.x)
                + (self.result[ru_corner.id][0].x - self.result[lu_corner.id][0].x)
                + (ru_corner.upper_right_corner.x - ru_corner.get_middle_point().x)
            ),
        )

        self.height = (
            (lb_corner.lower_left_corner.y - lb_corner.get_middle_point().y)
            + (self.result[lu_corner.id][0].y - self.result[lb_corner.id][0].y)
            + (lu_corner.get_middle_point().y - lu_corner.upper_left_corner.y)
        )

        self.height = max(
            self.height,
            (
                (rb_corner.lower_left_corner.y - rb_corner.get_middle_point().y)
                + (self.result[ru_corner.id][0].y - self.result[rb_corner.id][0].y)
                + (ru_corner.get_middle_point().y - ru_corner.upper_left_corner.y)
            ),
        )

    def flatten_puzzle(self, bottom_right_piece: PuzzlePiece) -> None:
        corner_point = bottom_right_piece.lower_right_corner
        middle_point = bottom_right_piece.get_middle_point()
        offset_angle = -Point(0, 0).get_angle(
            Point(
                self.result[bottom_right_piece.id][0].x + (corner_point.x - middle_point.x),
                self.result[bottom_right_piece.id][0].y + (corner_point.y - middle_point.y),
            )
        )

        # Can't overwrite tuple values, so need to replace tuple itself
        # pylint: disable=consider-using-dict-items
        for key in self.result:
            (point, angle) = self.result[key]
            point.rotate_point(corner_point, offset_angle)
            angle += offset_angle
            self.result[key] = (point, angle)

    def align_piece(
        self,
        current_piece: tuple[int, int, PuzzlePiece],
        height: int,
        solved_puzzle: list[list[PuzzlePiece]],
    ) -> None:
        (i, j, puzzle_piece) = current_piece
        assert not (i == 0 and j == 0)
        middle_point = self.piece_to_middle[puzzle_piece]
        x_shift, y_shift = (0.0, 0.0)
        if i == 0:  # there is only a reference piece on the left
            # implicated: j != 0
            own_corner = puzzle_piece.lower_left_corner
            reference_piece = solved_puzzle[height - i - 1][j - 1]
            reference_corner = reference_piece.lower_right_corner
            angle = self.get_rotation(
                reference_piece.upper_right_corner,
                reference_piece.lower_right_corner,
                puzzle_piece.upper_left_corner,
                puzzle_piece.lower_left_corner,
            )
            x_shift = self.shift_between_pieces
        else:  # there is at least the reference piece on the bottom
            # implicated: i != 0
            own_corner = puzzle_piece.lower_left_corner
            reference_piece = solved_puzzle[height - i][j]
            reference_corner = reference_piece.upper_left_corner
            angle = self.get_rotation(
                reference_piece.upper_left_corner,
                reference_piece.upper_right_corner,
                puzzle_piece.lower_left_corner,
                puzzle_piece.lower_right_corner,
            )
            y_shift = self.shift_between_pieces

        reference_middle_point = reference_piece.get_middle_point()
        own_corner = copy.deepcopy(own_corner)
        own_corner.rotate_point(middle_point, angle)
        self.result[puzzle_piece.id] = (
            Point(
                self.result[reference_piece.id][0].x
                + (reference_corner.x - reference_middle_point.x)
                + (middle_point.x - own_corner.x)
                + x_shift,
                self.result[reference_piece.id][0].y
                + (reference_corner.y - reference_middle_point.y)
                + (middle_point.y - own_corner.y)
                + y_shift,
            ),
            angle + puzzle_piece.get_rotation_in_rad(),
        )

    def generate_piece_positions(
        self, solved_puzzle: list[list[PuzzlePiece]]
    ) -> dict[str, PlacedPiece]:
        """
        param:
        solved_puzzle: matrix of puzzle pieces
        The list of Edges also needs to have the top edge first followed by the rest in clockwise
        order

        Returns a dictionary of tuples having the following components: x, y, rot
        The key of the dictionary is the piece id
        x and y are the coordinates of the piece
        rot is the rotation of the original piece in rad
        """
        for i, line in enumerate(solved_puzzle):
            for j, piece in enumerate(line):
                og_piece = self.original_puzzle.get_piece(piece.id)
                while og_piece.rotation != piece.rotation:
                    og_piece.rotate_edges()
                solved_puzzle[i][j] = og_piece
        self.result = {}
        height = len(solved_puzzle)
        for i, line in enumerate(reversed(solved_puzzle)):
            for j, puzzle_piece in enumerate(line):
                if i == 0 and j == 0:  # first piece
                    middle_point = self.piece_to_middle[puzzle_piece]
                    lower_left_corner = puzzle_piece.lower_left_corner
                    self.result[puzzle_piece.id] = (
                        Point(
                            middle_point.x - lower_left_corner.x,
                            middle_point.y - lower_left_corner.y,
                        ),
                        puzzle_piece.get_rotation_in_rad(),
                    )
                else:
                    self.align_piece((i, j, puzzle_piece), height, solved_puzzle)

        self.flatten_puzzle(solved_puzzle[-1][-1])
        self.calculation_dimension(solved_puzzle)
        self.shift_puzzle()
        return {i: PlacedPiece(j[0].x, j[0].y, j[1]) for (i, j) in self.result.items()}
