import copy

import numpy as np
import numpy.typing as npt

from puzzle_solver.model import PuzzlePiece, Point, Edge
from puzzle_solver.piece_placer.placed_piece import PlacedPiece


def get_relative_corners_of_piece(piece: PuzzlePiece) -> tuple[Point, Point, Point, Point]:
    """
    Returns the corners of a piece in the order: upper left, upper right, lower right, lower left.
    """

    # get coorindates
    corner_1 = copy.deepcopy(piece.edges[0].points[0])
    corner_2 = copy.deepcopy(piece.edges[2].points[0])
    corner_3 = copy.deepcopy(piece.edges[0].points[-1])
    corner_4 = copy.deepcopy(piece.edges[2].points[-1])

    # get corners by sorting them by y and x coordinates
    corners = [corner_1, corner_2, corner_3, corner_4]
    upper_corners = sorted(corners, key=lambda p: p.y, reverse=True)[0:2]  # upper corners first
    lower_corners = sorted(corners, key=lambda p: p.y)[0:2]  # lower corners last

    upper_left = sorted(upper_corners, key=lambda p: p.x)[0]  # left upper corner
    upper_right = sorted(upper_corners, key=lambda p: p.x, reverse=True)[0]  # right upper corner
    lower_left = sorted(lower_corners, key=lambda p: p.x)[0]  # left lower corner
    lower_right = sorted(lower_corners, key=lambda p: p.x, reverse=True)[0]  # right lower corner

    # make relative to the middle point of the piece
    middle_point = piece.get_middle_point()
    upper_left = upper_left - middle_point
    upper_right = upper_right - middle_point
    lower_left = lower_left - middle_point
    lower_right = lower_right - middle_point

    assert upper_left.x <= upper_right.x, "Upper left corner must be left of upper right corner"
    assert lower_left.x <= lower_right.x, "Lower left corner must be left of lower right corner"
    assert upper_left.y >= lower_left.y, "Upper left corner must be above lower left corner"
    assert upper_right.y >= lower_right.y, "Upper right corner must be above lower right corner"

    return upper_left, upper_right, lower_right, lower_left


def get_relative_lower_left_corner(piece: PuzzlePiece) -> Point:
    """
    Returns the lower left corner of a piece.
    """
    relative_corners = get_relative_corners_of_piece(piece)
    return relative_corners[3]  # lower left corner


def get_relative_upper_right_corner(piece: PuzzlePiece) -> Point:
    """
    Returns the upper right corner of a piece.
    """
    relative_corners = get_relative_corners_of_piece(piece)
    return relative_corners[1]  # upper right corner


def get_relative_upper_left_corner(piece: PuzzlePiece) -> Point:
    """
    Returns the upper left corner of a piece.
    """
    relative_corners = get_relative_corners_of_piece(piece)
    return relative_corners[0]  # upper left corner


def get_relative_lower_right_corner(piece: PuzzlePiece) -> Point:
    """
    Returns the lower right corner of a piece.
    """
    relative_corners = get_relative_corners_of_piece(piece)
    return relative_corners[2]  # lower right corner


class LinProgPiecePlacer:
    def __init__(self, pieces: list[PuzzlePiece]):
        self.unsorted_pieces = pieces
        self.result: dict[str, PlacedPiece] = {}
        self.constraint_matrix: npt.NDArray[np.float64] = np.zeros((0, 0))
        self.epsilon_vector: npt.NDArray[np.float64] = np.zeros((0, 0))
        self.current_constraint_row = -1

        self.puzzle_row_count = 0
        self.puzzle_column_count = 0

    @staticmethod
    def horizontal_minimal_distance_constraint(
        a: Point, b: Point
    ) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64], float]:
        """
        Generates a constraint to minimize the horizontal distance between two corners. It must be placed at
        the right offset in the global constraint matrix in the same row. The constraint is formulated as a linear equation.

        Args:
            a: The first point (corner of the first piece)
            b: The second point (corner of the second piece)

        Returns:
            a_constraint: The constraint vector for the first point (must be inserted in the constraint matrix)
            b_constraint: The constraint vector for the second point (must be inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be inserted in the epsilon vector)

        """
        constraint_a = np.array(
            [
                1,  # A_x
                0,  # A_y
                -a.y,  # A_angle
            ]
        )

        constraint_b = np.array(
            [
                -1,  # B_x
                0,  # B_y
                b.y,  # B_angle
            ]
        )

        epsilon = -a.x + b.x  # epsilon

        return constraint_a, constraint_b, epsilon

    @staticmethod
    def vertical_minimal_distance_constraint(
        a: Point, b: Point
    ) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64], float]:
        """
        Generates a constraint to minimize the vertical distance between two corners. It must be placed at
        the right offset in the global constraint matrix in the same row. The constraint is formulated as a linear equation.

        Args:
            a: The first point (corner of the first piece)
            b: The second point (corner of the second piece)

        Returns:
            a_constraint: The constraint vector for the first point (must be inserted in the constraint matrix)
            b_constraint: The constraint vector for the second point (must be inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be inserted in the epsilon vector)

        """
        constraint_a = np.array(
            [
                0,  # A_x
                1,  # A_y
                a.x,  # A_angle
            ]
        )

        constraint_b = np.array(
            [
                0,  # B_x
                -1,  # B_y
                -b.x,  # B_angle
            ]
        )

        epsilon = -a.y + b.y

        return constraint_a, constraint_b, epsilon

    @staticmethod
    def align_with_horizontal_axis_constraint(a: Point) -> tuple[npt.NDArray[np.float64], float]:
        """
        Generates a constraint to minimize the distance between a point and the horizontal axis (y=0).
        It must be placed at the right offset in the global constraint matrix. The constraint is formulated as a linear equation.

        Returns:
            constraint: The constraint vector for the point to horizontal axis constraint (must be inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be inserted in the epsilon vector)
        """
        constraint = np.array(
            [
                0,  # A_x
                1,  # A_y
                a.x,  # A_angle
            ]
        )

        epsilon = -a.y  # epsilon

        return constraint, epsilon

    @staticmethod
    def align_with_vertical_axis_constraint(a: Point) -> tuple[npt.NDArray[np.float64], float]:
        """
        Generates a constraint to minimize the distance between a point and the vertical axis (x=0).
        It must be placed at the right offset in the global constraint matrix. The constraint is formulated as a linear equation.

        Returns:
            constraint: The constraint vector for the point to vertical axis constraint (must be inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be inserted in the epsilon vector)
        """
        constraint = np.array(
            [
                1,  # A_x
                0,  # A_y
                -a.y,  # A_angle
            ]
        )

        epsilon = -a.x

        return constraint, epsilon

    def next_constraint_row(self) -> None:
        """
        Moves to the next row in the constraint matrix.
        """
        self.current_constraint_row += 1

    def insert_into_constraint_row(
        self, piece_index: int, constraint: npt.NDArray[np.float64]
    ) -> None:
        """
        Inserts a constraint vector into the current row of the constraint matrix at the right offset.

        Args:
            piece_index: The index of the piece in the constraint matrix
            constraint: The constraint vector to insert
        """
        constraint_matrix_offset = piece_index * 3
        self.constraint_matrix[
            self.current_constraint_row,
            constraint_matrix_offset : constraint_matrix_offset + len(constraint),
        ] = constraint

    def set_constraint_row_epsilon(self, epsilon: float) -> None:
        """
        Sets the epsilon value for the current constraint row in the epsilon vector.

        Args:
            epsilon: The epsilon value to set
        """
        self.epsilon_vector[self.current_constraint_row] = epsilon

    def add_manhatten_distance_constraint(
        self, corner_a: Point, corner_b: Point, piece_a_offset: int, piece_b_offset: int
    ) -> None:
        """
        Adds a manhattan distance constraint between two corners of two pieces.
        The constraint is formulated as a linear equation and must be placed at the right offset in the global constraint matrix.

        Args:
            corner_a: The first corner point (corner of the first piece)
            corner_b: The second corner point (corner of the second piece)
            piece_a: The first puzzle piece
            piece_b: The second puzzle piece
        """

        # minimizes horizontal distance between two corners
        hor_constraint_a, hor_constraint_b, hor_epsilon = (
            LinProgPiecePlacer.horizontal_minimal_distance_constraint(corner_a, corner_b)
        )
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_a_offset, hor_constraint_a)
        self.insert_into_constraint_row(piece_b_offset, hor_constraint_b)
        self.set_constraint_row_epsilon(hor_epsilon)

        # minimizes vertical distance between two corners
        ver_constraint_a, ver_constraint_b, ver_epsilon = (
            LinProgPiecePlacer.vertical_minimal_distance_constraint(corner_a, corner_b)
        )
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_a_offset, ver_constraint_a)
        self.insert_into_constraint_row(piece_b_offset, ver_constraint_b)
        self.set_constraint_row_epsilon(ver_epsilon)

    def add_vertical_axis_anchor_constraint(self, piece: PuzzlePiece, piece_offset: int) -> None:
        """
        Adds a constraint to align the left edge of a piece with the vertical axis (x=0).
        The constraint is formulated as a linear equation and must be placed at the right offset in the global constraint matrix.

        Args:
            piece: The puzzle piece to align
            piece_offset: The index of the piece in the constraint matrix
        """
        upper_left_corner = get_relative_upper_left_corner(piece)
        lower_left_corner = get_relative_lower_left_corner(piece)

        constraint_upper_corner, epsilon_upper_corner = (
            LinProgPiecePlacer.align_with_vertical_axis_constraint(upper_left_corner)
        )
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_offset, constraint_upper_corner)
        self.set_constraint_row_epsilon(epsilon_upper_corner)

        constraint_lower_corner, epsilon_lower_corner = (
            LinProgPiecePlacer.align_with_vertical_axis_constraint(lower_left_corner)
        )
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_offset, constraint_lower_corner)
        self.set_constraint_row_epsilon(epsilon_lower_corner)

    def add_horizontal_axis_anchor_constraint(self, piece: PuzzlePiece, piece_offset: int) -> None:
        """
        Adds a constraint to align the bottom edge of a piece with the horizontal axis (y=0).
        The constraint is formulated as a linear equation and must be placed at the right offset in the global constraint matrix.

        Args:
            piece: The puzzle piece to align
            piece_offset: The index of the piece in the constraint matrix
        """
        left_bottom_corner = get_relative_lower_left_corner(piece)
        right_bottom_corner = get_relative_lower_right_corner(piece)

        constraint_left_corner, epsilon_left_corner = (
            LinProgPiecePlacer.align_with_horizontal_axis_constraint(left_bottom_corner)
        )
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_offset, constraint_left_corner)
        self.set_constraint_row_epsilon(epsilon_left_corner)

        constraint_right_corner, epsilon_right_corner = (
            LinProgPiecePlacer.align_with_horizontal_axis_constraint(right_bottom_corner)
        )
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_offset, constraint_right_corner)
        self.set_constraint_row_epsilon(epsilon_right_corner)

    def generate_piece_positions(
        self, solved_puzzle: list[list[PuzzlePiece]]
    ) -> dict[str, PlacedPiece]:
        self.puzzle_row_count = len(solved_puzzle)
        self.puzzle_column_count = len(solved_puzzle[0])
        self.new_constraint_matrix()

        # get the index of a piece in the constraint matrix
        def index_of_piece_at(row_index: int, column_index: int) -> int:
            return row_index * len(solved_puzzle[0]) + column_index

        # step through rows and add horizontal constraints
        for row in range(self.puzzle_row_count):
            for i in range(self.puzzle_column_count - 1):

                # neighboring pieces (horizontal)
                left_piece = solved_puzzle[row][i]
                right_piece = solved_puzzle[row][i + 1]

                # extract corners (to connect upper left-right and lower left-right)
                upper_left_corner = get_relative_upper_right_corner(left_piece)
                lower_left_corner = get_relative_lower_right_corner(left_piece)
                upper_right_corner = get_relative_upper_left_corner(right_piece)
                lower_right_corner = get_relative_lower_left_corner(right_piece)

                # we need to insert the constraints at the right position in the constraint matrix
                left_piece_offset = index_of_piece_at(row, i)
                right_piece_offset = index_of_piece_at(row, i + 1)

                self.add_manhatten_distance_constraint(
                    upper_left_corner, upper_right_corner, left_piece_offset, right_piece_offset
                )
                self.add_manhatten_distance_constraint(
                    lower_left_corner, lower_right_corner, left_piece_offset, right_piece_offset
                )

        # step through columns and add vertical constraints
        for column in range(self.puzzle_column_count):
            for i in range(self.puzzle_row_count - 1):

                # neighboring pieces (vertical)
                upper_piece = solved_puzzle[i][column]
                lower_piece = solved_puzzle[i + 1][column]

                # extract corners (to connect left upper-lower and right upper-lower)
                upper_left_corner = get_relative_lower_left_corner(upper_piece)
                upper_right_corner = get_relative_lower_right_corner(upper_piece)
                lower_left_corner = get_relative_upper_left_corner(lower_piece)
                lower_right_corner = get_relative_upper_right_corner(lower_piece)

                # we need to insert the constraints at the right position in the constraint matrix
                upper_piece_offset = index_of_piece_at(i, column)
                lower_piece_offset = index_of_piece_at(i + 1, column)

                self.add_manhatten_distance_constraint(
                    upper_left_corner, lower_left_corner, upper_piece_offset, lower_piece_offset
                )
                self.add_manhatten_distance_constraint(
                    upper_right_corner, lower_right_corner, upper_piece_offset, lower_piece_offset
                )

        # add constraints to left edge of the puzzle to minimize distance to the vertical axis
        for row in range(self.puzzle_row_count):
            piece = solved_puzzle[row][0]
            piece_offset = index_of_piece_at(row, 0)

            self.add_vertical_axis_anchor_constraint(piece, piece_offset)

        # add constraints to lower edge of the puzzle to minimize distance to the horizontal axis
        for column in range(self.puzzle_column_count):
            bottom_row_index = self.puzzle_row_count - 1
            piece = solved_puzzle[bottom_row_index][column]
            piece_offset = index_of_piece_at(bottom_row_index, column)

            self.add_horizontal_axis_anchor_constraint(piece, piece_offset)

        # after all constraints have been added, we can solve
        v, *_ = np.linalg.lstsq(self.constraint_matrix, self.epsilon_vector, rcond=None)

        # errors = self.constraint_matrix @ v - self.epsilon_vector
        # Print error floats in decimal form, not exponential
        # np.set_printoptions(suppress=True, formatter={'float_kind': '{:.8f}'.format})
        # print("Constraint errors (should be close to zero):")
        # print(errors)

        # iterate over our result vector and snatch everything we need
        for row in range(self.puzzle_row_count):
            for column in range(self.puzzle_column_count):
                piece = solved_puzzle[row][column]

                piece_offset = index_of_piece_at(row, column) * 3
                x = v[piece_offset]
                y = v[piece_offset + 1]
                angle = v[piece_offset + 2]

                self.result[piece.id] = PlacedPiece(x, y, angle)

        return self.result

    def new_constraint_matrix(self) -> None:
        # width of the matrix (= number of parameters)
        param_count = len(self.unsorted_pieces) * 3  # x, y, angle

        # constraints for spaces between pieces (vertical and horizontal)
        constraint_count = (
            4 * (self.puzzle_row_count - 1) * self.puzzle_column_count
            + 4 * (self.puzzle_column_count - 1) * self.puzzle_row_count
        )

        # constraints for the left and bottom edges of the puzzle to align with x and y axis
        constraint_count += self.puzzle_row_count * 2 + self.puzzle_column_count * 2

        # build empty matrix
        self.constraint_matrix = np.zeros((constraint_count, param_count))
        self.epsilon_vector = np.zeros(constraint_count)
        self.current_constraint_row = -1


class PiecePlacer:

    def __init__(self, original_puzzle: list[PuzzlePiece], shift_between_pieces: float = 10):
        self.shift_between_pieces = shift_between_pieces
        self.piece_to_middle: dict[PuzzlePiece, Point] = {
            i: i.get_middle_point() for i in original_puzzle
        }
        self.result: dict[str, tuple[Point, float]] = {}
        self.width: float = -1.0
        self.height: float = -1.0

    @staticmethod
    def get_rotation(edge_1: Edge, edge_2: Edge) -> float:
        point_1_1 = edge_1.points[0]
        point_1_2 = edge_1.points[-1]
        point_2_1 = copy.deepcopy(edge_2.points[0])
        point_2_2 = copy.deepcopy(edge_2.points[-1])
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
            (lb_corner.get_middle_point().x - lb_corner.edges[-1].points[-1].x)
            + (self.result[rb_corner.id][0].x - self.result[lb_corner.id][0].x)
            + (rb_corner.edges[1].points[-1].x - rb_corner.get_middle_point().x)
        )

        self.width = max(
            self.width,
            (
                (lu_corner.get_middle_point().x - lu_corner.edges[-1].points[0].x)
                + (self.result[ru_corner.id][0].x - self.result[lu_corner.id][0].x)
                + (ru_corner.edges[0].points[-1].x - ru_corner.get_middle_point().x)
            ),
        )

        self.height = (
            (lb_corner.edges[-1].points[-1].y - lb_corner.get_middle_point().y)
            + (self.result[lu_corner.id][0].y - self.result[lb_corner.id][0].y)
            + (lu_corner.get_middle_point().y - lu_corner.edges[-1].points[0].y)
        )

        self.height = max(
            self.height,
            (
                (rb_corner.edges[-1].points[-1].y - rb_corner.get_middle_point().y)
                + (self.result[ru_corner.id][0].y - self.result[rb_corner.id][0].y)
                + (ru_corner.get_middle_point().y - ru_corner.edges[-1].points[0].y)
            ),
        )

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
        self.calculation_dimension(solved_puzzle)
        self.shift_puzzle()
        return {i: PlacedPiece(j[0].x, j[0].y, j[1]) for (i, j) in self.result.items()}
