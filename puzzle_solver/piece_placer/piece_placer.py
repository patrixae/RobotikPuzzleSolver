import copy

from puzzle_solver.model import PuzzlePiece, Point, Edge
from puzzle_solver.piece_placer.placed_piece import PlacedPiece


class PiecePlacer:

    def __init__(self, original_puzzle: list[PuzzlePiece], shift_between_pieces: float = 10):
        self.shift_between_pieces = shift_between_pieces
        self.piece_to_middle: dict[PuzzlePiece, Point] = {
            i: i.get_middle_point() for i in original_puzzle
        }
        self.result: dict[str, tuple[Point, float]] = {}

    @staticmethod
    def get_rotation(edge_1: Edge, edge_2: Edge) -> float:
        point_1_1 = edge_1.points[0]
        point_1_2 = edge_1.points[-1]
        point_2_1 = copy.deepcopy(edge_2.points[0])
        point_2_2 = copy.deepcopy(edge_2.points[-1])
        shifted_point_2_2 = point_2_2 - (point_2_1 - point_1_1)
        return point_1_1.get_angle(point_1_2) - point_1_1.get_angle(shifted_point_2_2)

    def shift_puzzle(self, solved_puzzle: list[list[PuzzlePiece]]) -> None:
        corners = [[solved_puzzle[i][0], solved_puzzle[i][-1]] for i in [0, -1]]



        min_x = min([i[0].x for key, i in self.result.items()])
        min_y = min([i[0].y for key, i in self.result.items()])
        shift_x = min_x if min_x < 0 else 0
        shift_y = min_y if min_y < 0 else 0
        shift_point = Point(shift_x, shift_y)

        # Can't overwrite tuple values, so need to replace tuple itself
        # pylint: disable=consider-using-dict-items
        for key in self.result:
            (point, angle) = self.result[key]
            self.result[key] = (point - shift_point, angle)

    def flatten_puzzle(self, bottom_right_piece: PuzzlePiece) -> None:
        corner_point = bottom_right_piece.edges[1].points[-1]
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
            own_corner = puzzle_piece.edges[-1].points[-1]
            reference_piece = solved_puzzle[height - i - 1][j - 1]
            reference_corner = reference_piece.edges[1].points[-1]
            angle = self.get_rotation(reference_piece.edges[1], puzzle_piece.edges[-1])
            x_shift = self.shift_between_pieces
        else:  # there is at least the reference piece on the bottom
            # implicated: i != 0
            own_corner = puzzle_piece.edges[2].points[-1]
            reference_piece = solved_puzzle[height - i][j]
            reference_corner = reference_piece.edges[0].points[-1]
            angle = self.get_rotation(reference_piece.edges[0], puzzle_piece.edges[2])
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
        self.result = {}
        height = len(solved_puzzle)
        for i, line in enumerate(reversed(solved_puzzle)):
            for j, puzzle_piece in enumerate(line):
                if i == 0 and j == 0:  # first piece
                    middle_point = self.piece_to_middle[puzzle_piece]
                    left_lower_corner = puzzle_piece.edges[-1].points[-1]
                    self.result[puzzle_piece.id] = (
                        Point(
                            middle_point.x - left_lower_corner.x,
                            middle_point.y - left_lower_corner.y,
                        ),
                        0,
                    )
                else:
                    self.align_piece((i, j, puzzle_piece), height, solved_puzzle)

        self.flatten_puzzle(solved_puzzle[-1][-1])
        #self.shift_puzzle()
        return {i: PlacedPiece(j[0].x, j[0].y, j[1]) for (i, j) in self.result.items()}
