import copy
import numpy as np
import numpy.typing as npt
import math

from puzzle_solver.model import PuzzlePiece, Point
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.piece_placer.placed_piece import PlacedPiece
from puzzle_solver.piece_placer.util import shift_puzzle, calculation_dimension


def get_relative_coords(piece: PuzzlePiece, point: Point) -> Point:
    """
    Returns the point relative to the piece's position and rotation.
    The point is rotated around the piece's middle point and then translated
    to the piece's position.

    Args:
        piece: The puzzle piece
        point: The point to transform

    Returns:
        The transformed point relative to the piece
    """
    return point - piece.get_middle_point()


# pylint: disable=too-many-instance-attributes
class LinProgPiecePlacer:
    def __init__(self, unsolved_puzzle: Puzzle):
        self.unsolved_puzzle = unsolved_puzzle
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
        Generates a constraint to minimize the horizontal distance between two corners.
        It must be placed at the right offset in the global constraint matrix in
        the same row. The constraint is formulated as a linear equation.

        Args:
            a: The first point (corner of the first piece)
            b: The second point (corner of the second piece)

        Returns:
            a_constraint: The constraint vector for the first point (must be
                inserted in the constraint matrix)
            b_constraint: The constraint vector for the second point (must be
                inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be
                inserted in the epsilon vector)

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
        Generates a constraint to minimize the vertical distance between two corners.
        It must be placed at the right offset in the global constraint matrix in the
        same row. The constraint is formulated as a linear equation.

        Args:
            a: The first point (corner of the first piece)
            b: The second point (corner of the second piece)

        Returns:
            a_constraint: The constraint vector for the first point (must be
                inserted in the constraint matrix)
            b_constraint: The constraint vector for the second point (must be
                inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be inserted
                in the epsilon vector)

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
        Generates a constraint to minimize the distance between a point
        and the horizontal axis (y=0). It must be placed at the right offset
        in the global constraint matrix. The constraint is formulated as a linear equation.

        Returns:
            constraint: The constraint vector for the point to horizontal axis
                constraint (must be inserted in the constraint matrix)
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
        It must be placed at the right offset in the global constraint matrix.
        The constraint is formulated as a linear equation.

        Returns:
            constraint: The constraint vector for the point to vertical axis
                constraint (must be inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be
                inserted in the epsilon vector)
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
        Inserts a constraint vector into the current row of the constraint
        matrix at the right offset.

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
        The constraint is formulated as a linear equation and must be placed
            at the right offset in the global constraint matrix.

        Args:
            corner_a: The first corner point (corner of the first piece)
            corner_b: The second corner point (corner of the second piece)
            piece_a: The first puzzle piece
            piece_b: The second puzzle piece
        """

        # minimizes horizontal distance between two corners
        (
            hor_constraint_a,
            hor_constraint_b,
            hor_epsilon,
        ) = LinProgPiecePlacer.horizontal_minimal_distance_constraint(corner_a, corner_b)
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_a_offset, hor_constraint_a)
        self.insert_into_constraint_row(piece_b_offset, hor_constraint_b)
        self.set_constraint_row_epsilon(hor_epsilon)

        # minimizes vertical distance between two corners
        (
            ver_constraint_a,
            ver_constraint_b,
            ver_epsilon,
        ) = LinProgPiecePlacer.vertical_minimal_distance_constraint(corner_a, corner_b)
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_a_offset, ver_constraint_a)
        self.insert_into_constraint_row(piece_b_offset, ver_constraint_b)
        self.set_constraint_row_epsilon(ver_epsilon)

    def add_vertical_axis_anchor_constraint(self, piece: PuzzlePiece, piece_offset: int) -> None:
        """
        Adds a constraint to align the left edge of a piece with the vertical axis (x=0).
        The constraint is formulated as a linear equation and must be placed
        at the right offset in the global constraint matrix.

        Args:
            piece: The puzzle piece to align
            piece_offset: The index of the piece in the constraint matrix
        """
        upper_left_corner = get_relative_coords(piece, piece.upper_left_corner)
        lower_left_corner = get_relative_coords(piece, piece.lower_left_corner)

        (
            constraint_upper_corner,
            epsilon_upper_corner,
        ) = LinProgPiecePlacer.align_with_vertical_axis_constraint(upper_left_corner)
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_offset, constraint_upper_corner)
        self.set_constraint_row_epsilon(epsilon_upper_corner)

        (
            constraint_lower_corner,
            epsilon_lower_corner,
        ) = LinProgPiecePlacer.align_with_vertical_axis_constraint(lower_left_corner)
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_offset, constraint_lower_corner)
        self.set_constraint_row_epsilon(epsilon_lower_corner)

    def add_horizontal_axis_anchor_constraint(self, piece: PuzzlePiece, piece_offset: int) -> None:
        """
        Adds a constraint to align the bottom edge of a piece with the horizontal axis (y=0).
        The constraint is formulated as a linear equation and must be placed
        at the right offset in the global constraint matrix.

        Args:
            piece: The puzzle piece to align
            piece_offset: The index of the piece in the constraint matrix
        """
        left_bottom_corner = get_relative_coords(piece, piece.lower_left_corner)
        right_bottom_corner = get_relative_coords(piece, piece.lower_right_corner)

        (
            constraint_left_corner,
            epsilon_left_corner,
        ) = LinProgPiecePlacer.align_with_horizontal_axis_constraint(left_bottom_corner)
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_offset, constraint_left_corner)
        self.set_constraint_row_epsilon(epsilon_left_corner)

        (
            constraint_right_corner,
            epsilon_right_corner,
        ) = LinProgPiecePlacer.align_with_horizontal_axis_constraint(right_bottom_corner)
        self.next_constraint_row()
        self.insert_into_constraint_row(piece_offset, constraint_right_corner)
        self.set_constraint_row_epsilon(epsilon_right_corner)

    def generate_piece_positions(self, orig_solved_puzzle: list[list[PuzzlePiece]], max_iterations = 10, angle_threshold = 0.2) -> dict[str, PlacedPiece]:
        """
        Generates the positions of the pieces in the solved puzzle using linear programming.
        The pieces are placed in a way that minimizes the distance between neighboring pieces
        and aligns the edges with the axes.

        Args:
            solved_puzzle: The solved puzzle with pieces in their final positions
            max_iterations: Maximum number of iterations to refine piece positions
            angle_threshold: Threshold for angle adjustment

        Returns:
            A dictionary mapping piece IDs to their placed positions
        """
        self.result = {}
        max_iterations = max(1, max_iterations)  # Ensure at least one iteration
    
        # The solver modifies points in the puzzle pieces, so we need to copy
        # the solved rotations over to the original pieces and work with them.
        solved_puzzle = copy.deepcopy(orig_solved_puzzle)
        for i, line in enumerate(orig_solved_puzzle):
            for j, piece in enumerate(line):
                original_piece = copy.deepcopy(self.unsolved_puzzle.get_piece(piece.id))
                while original_piece.rotation != piece.rotation:
                    original_piece.rotate_edges()
                solved_puzzle[i][j] = original_piece

        piece_rotations = {piece.id: 0.0 for line in solved_puzzle for piece in line}

        for _ in range(max_iterations):
            self.result = self.solver_iteration(solved_puzzle)

            # Get pieces with angles that exceed the threshold
            exceeding_threshold = [placed for placed in self.result.values() if abs(placed.angle) >= math.radians(angle_threshold)]
            max_angle = math.degrees(max(abs(placed.angle) for placed in self.result.values()))
            print (f"Max angle in iteration: {max_angle:.2f} degrees with {len(exceeding_threshold)} pieces exceeding threshold {angle_threshold:.2f} degrees")

            # Apply angles to the pieces in the solved puzzle
            for i, line in enumerate(solved_puzzle):
                for j, piece in enumerate(line):
                    placed = self.result.get(piece.id)
                    piece.rotate_points(placed.angle)
                    piece_rotations[piece.id] += placed.angle
                    solved_puzzle[i][j] = piece

            # Check if angles are within threshold, if not, adjust
            if len(exceeding_threshold) == 0:
                break
        
        # after the last iteration, we need to set the final angles
        for line in solved_puzzle:
            for piece in line:
                placed = self.result.get(piece.id)
                placed.angle = piece_rotations[piece.id] + piece.get_rotation_in_rad()

        return self.result

    def solver_iteration(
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
                upper_left_corner = get_relative_coords(left_piece, left_piece.upper_right_corner)
                lower_left_corner = get_relative_coords(left_piece, left_piece.lower_right_corner)
                upper_right_corner = get_relative_coords(right_piece, right_piece.upper_left_corner)
                lower_right_corner = get_relative_coords(right_piece, right_piece.lower_left_corner)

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
                upper_left_corner = get_relative_coords(upper_piece, upper_piece.lower_left_corner)
                upper_right_corner = get_relative_coords(
                    upper_piece, upper_piece.lower_right_corner
                )
                lower_left_corner = get_relative_coords(lower_piece, lower_piece.upper_left_corner)
                lower_right_corner = get_relative_coords(
                    lower_piece, lower_piece.upper_right_corner
                )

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

        # iterate over our result vector and snatch everything we need
        result = {}
        for row in range(self.puzzle_row_count):
            for column in range(self.puzzle_column_count):
                piece = solved_puzzle[row][column]

                # extract optimal position and angle from the result vector
                piece_offset = index_of_piece_at(row, column) * 3
                x = v[piece_offset]
                y = v[piece_offset + 1]
                angle = v[piece_offset + 2]  # relative to the piece's current rotation

                result[piece.id] = PlacedPiece(x, y, angle)

        _, h = calculation_dimension(solved_puzzle, result)
        shift_puzzle(result, h)
        return result

    def new_constraint_matrix(self) -> None:
        # width of the matrix (= number of parameters)
        piece_count = self.puzzle_row_count * self.puzzle_column_count
        param_count = piece_count * 3  # x, y, angle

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
