import copy

from puzzle_solver.model import PuzzlePiece, Point, Edge
from puzzle_solver.piece_placer.placed_piece import PlacedPiece

import numpy as np
import math

class LinearPiecePlacer:
    def __init__(self, pieces: list[PuzzlePiece]):
        self.unsorted_pieces = pieces
        self.result: dict[str, tuple[Point, float]] = {}

    @staticmethod
    def _formulate_point_to_point_constraint(a: Point, b: Point) -> tuple[np.ndarray, np.ndarray, float]:
        """
        Generates a constraint to minimize the distance between two corners. It must be placed at 
        the right offset in the global constraint matrix in the same row. The constraint is formulated as a linear equation.

        These constraints derive from the manhattan distance between the two points and a linearlized
        rotation matrix. 

        Args:
            a: The first point (corner of the first piece)
            b: The second point (corner of the second piece)

        Returns:
            a_constraint: The constraint vector for the first point (must be inserted in the constraint matrix)
            b_constraint: The constraint vector for the second point (must be inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be inserted in the epsilon vector)

        """
        a_constraint = np.array([
            1,                  # A_x
            1,                  # A_y
            a.x - a.y,          # A_angle  
        ])

        b_constraint = np.array([
            -1,                 # B_x 
            -1,                 # B_y
            b.y - b.x,          # B_angle
        ])

        epsilon = -a.x - b.x - a.y - b.y # epsilon

        return a_constraint, b_constraint, epsilon

    @staticmethod
    def _formulate_point_to_horizontal_axis_constraint(a: Point) -> tuple[np.ndarray, float]:
        """
        Generates a constraint to minimize the distance between a point and the horizontal axis (y=0).
        It must be placed at the right offset in the global constraint matrix. The constraint is formulated as a linear equation.

        Returns:
            constraint: The constraint vector for the point to horizontal axis constraint (must be inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be inserted in the epsilon vector)
        """
        constraint = np.array([
            0,                  # A_x
            1,                  # A_y
            a.x,                # A_angle
        ])

        epsilon = -a.y  # epsilon

        return constraint, epsilon
    
    @staticmethod
    def _formulate_point_to_vertical_axis_constraint(a: Point) -> tuple[np.ndarray, float]:
        """
        Generates a constraint to minimize the distance between a point and the vertical axis (x=0).
        It must be placed at the right offset in the global constraint matrix. The constraint is formulated as a linear equation.

        Returns:
            constraint: The constraint vector for the point to vertical axis constraint (must be inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be inserted in the epsilon vector)
        """
        constraint = np.array([
            1,                  # A_x
            0,                  # A_y
            -a.y,               # A_angle
        ])

        epsilon = -a.x

        return constraint, epsilon

    def generate_piece_positions(self, solved_puzzle: list[list[PuzzlePiece]]) -> dict[str, PlacedPiece]:
        self.puzzle_row_count = len(solved_puzzle)
        self.puzzle_column_count = len(solved_puzzle[0])

        constraints = self._init_constraint_matrix()
        epsilons = np.zeros(constraints.shape[0])
        self.current_constraint_row = -1

        # get the index of a piece in the constraint matrix
        def index_of_piece_at(row_index: int, column_index: int) -> int:
            return row_index * len(solved_puzzle[0]) + column_index 

        # move to the next row in the constraint matrix
        def next_constraint():
            self.current_constraint_row += 1

        # place the constraint vector in the current row at the right offset
        def insert_piece_constraint(piece_index, constraint):
            constraint_matrix_offset = piece_index * 3 # each piece has 3 parameters (x, y, angle)
            constraints[self.current_constraint_row, constraint_matrix_offset:constraint_matrix_offset+len(constraint)] = constraint
        
        # insert the epsilon value for the current constraint
        def set_constraint_epsilon(epsilon):
            epsilons[self.current_constraint_row] = epsilon


        # step through rows and add horizontal constraints
        for row in range(self.puzzle_row_count):
            for i in range(self.puzzle_column_count - 1):

                # neighboring pieces (horizontal)
                left_piece = solved_puzzle[row][i]
                right_piece = solved_puzzle[row][i + 1]

                # get the edge pairs (left edge is facing right, and vice versa)
                left_edge = left_piece.right_edge
                right_edge = right_piece.left_edge

                # extract corners (to connect upper left-right and lower left-right)
                left_upper_corner = left_edge.points[0]
                left_lower_corner = left_edge.points[1]
                right_upper_corner = right_edge.points[0]
                right_lower_corner = right_edge.points[1]
                
                # connect left and right of the upper and lower corners
                constraint_left_upper, constraint_right_upper, epsilon_upper = LinearPiecePlacer._formulate_point_to_point_constraint(left_upper_corner, right_upper_corner)
                constraint_left_lower, constraint_right_lower, epsilon_lower = LinearPiecePlacer._formulate_point_to_point_constraint(left_lower_corner, right_lower_corner)

                # we need to insert the constraints at the right position in the constraint matrix
                left_piece_index = index_of_piece_at(row, i)
                right_piece_index = index_of_piece_at(row, i + 1)

                # insert constraint for upper corners
                next_constraint()
                insert_piece_constraint(left_piece_index, constraint_left_upper)
                insert_piece_constraint(right_piece_index, constraint_right_upper)
                set_constraint_epsilon(epsilon_upper)

                # insert constraint for lower corners
                next_constraint()
                insert_piece_constraint(left_piece_index, constraint_left_lower)
                insert_piece_constraint(right_piece_index, constraint_right_lower)
                set_constraint_epsilon(epsilon_lower)


        # step through columns and add vertical constraints
        for column in range(self.puzzle_column_count):
            for i in range(self.puzzle_row_count - 1):

                # neighboring pieces (vertical)
                upper_piece = solved_puzzle[i][column]
                lower_piece = solved_puzzle[i + 1][column]

                # get the edge pairs (upper edge is facing down, and vice versa)
                upper_edge = upper_piece.bottom_edge
                lower_edge = lower_piece.top_edge

                # extract corners (to connect left upper-lower and right upper-lower)
                upper_left_corner = upper_edge.points[0]
                upper_right_corner = upper_edge.points[1]
                lower_left_corner = lower_edge.points[0]
                lower_right_corner = lower_edge.points[1]

                # connect upper and lower of the left and right corners
                constraint_upper_left, constraint_lower_left, epsilon_left = LinearPiecePlacer._formulate_point_to_point_constraint(upper_left_corner, lower_left_corner)
                constraint_upper_right, constraint_lower_right, epsilon_right = LinearPiecePlacer._formulate_point_to_point_constraint(upper_right_corner, lower_right_corner)

                # we need to insert the constraints at the right position in the constraint matrix
                upper_piece_index = index_of_piece_at(i, column)
                lower_piece_index = index_of_piece_at(i + 1, column)

                # insert constraint for left corners
                next_constraint()
                insert_piece_constraint(upper_piece_index, constraint_upper_left)
                insert_piece_constraint(lower_piece_index, constraint_lower_left)
                set_constraint_epsilon(epsilon_left)

                # insert constraint for right corners
                next_constraint()
                insert_piece_constraint(upper_piece_index, constraint_upper_right)
                insert_piece_constraint(lower_piece_index, constraint_lower_right)
                set_constraint_epsilon(epsilon_right)


        # add constraints to left edge of the puzzle to minimize distance to the vertical axis
        for row in range(self.puzzle_row_count):
            piece = solved_puzzle[row][0]
            edge = piece.left_edge

            upper_corner = edge.points[0]
            lower_corner = edge.points[1]

            # formulate the constraint for the left edge (to minimize distance to vertical axis (x=0))
            constraint_upper_corner, epsilon_upper_corner = LinearPiecePlacer._formulate_point_to_vertical_axis_constraint(lower_corner)
            constraint_lower_corner, epsilon_lower_corner = LinearPiecePlacer._formulate_point_to_vertical_axis_constraint(upper_corner)
            
            # insert constraint for left edge
            piece_index = index_of_piece_at(row, 0)

            # constraint for upper corner
            next_constraint()
            insert_piece_constraint(piece_index, constraint_upper_corner)
            set_constraint_epsilon(epsilon_upper_corner)

            # constraint for lower corner
            next_constraint()
            insert_piece_constraint(piece_index, constraint_lower_corner)
            set_constraint_epsilon(epsilon_lower_corner)

        # add constraints to lower edge of the puzzle to minimize distance to the horizontal axis
        for column in range(self.puzzle_column_count):
            piece = solved_puzzle[0][column]
            edge = piece.bottom_edge

            left_corner = edge.points[0]
            right_corner = edge.points[1]

            # formulate constraints for the bottom edge (to minimize distance to horizontal axis (y=0))
            constraint_left_corner, epsilon_left_corner = LinearPiecePlacer._formulate_point_to_horizontal_axis_constraint(left_corner)
            constraint_right_corner, epsilon_right_corner = LinearPiecePlacer._formulate_point_to_horizontal_axis_constraint(right_corner)

            # insert constraint for bottom edge
            piece_index = index_of_piece_at(0, column)

            # constraint of left corner
            next_constraint()
            insert_piece_constraint(piece_index, constraint_left_corner)
            set_constraint_epsilon(epsilon_left_corner)

            # constraint for right corner
            next_constraint()
            insert_piece_constraint(piece_index, constraint_right_corner)
            set_constraint_epsilon(epsilon_right_corner)

        # after all constraints have been added, we can solve
        v, *_ = np.linalg.lstsq(constraints, epsilons, rcond=None)
        
        # iterate over our result vector and snatch everything we need
        for row in range(self.puzzle_row_count):
            for column in range(self.puzzle_column_count):
                piece = solved_puzzle[row][column]

                piece_index = index_of_piece_at(row, column) * 3
                x = v[piece_index]
                y = v[piece_index + 1]
                angle = v[piece_index + 2]

                self.result[piece.id] = PlacedPiece(x, y, angle)
            
        return self.result
                

    def _init_constraint_matrix(self) -> np.ndarray:
        # width of the matrix (= number of parameters)
        param_count = len(self.unsorted_pieces) * 3 # x, y, angle

        # height of the matrix (= number of constraints)
        # constraint_count = 4 * (self.puzzle_row_count - 1) * (self.puzzle_column_count - 1) # distances between pieces
        # constraint_count += 1 # distance to the origin of lower left piece
        # add more here
        
        # constraints for spaces between pieces (vertical and horizontal)
        constraint_count = 2 * (self.puzzle_row_count - 1) * self.puzzle_column_count + \
                          2 * (self.puzzle_column_count - 1) * self.puzzle_row_count
        
        # constraints for the left and bottom edges of the puzzle to align with x and y axis
        constraint_count += self.puzzle_row_count * 2 + self.puzzle_column_count * 2

        # build empty matrix
        constraint_matrix = np.zeros((constraint_count, param_count))
        return constraint_matrix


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

    def flatten_puzzle(self, bottom_right_piece: PuzzlePiece) -> None:
        corner_point = bottom_right_piece.edges[1].points[-1]
        middle_point = bottom_right_piece.get_middle_point()
        offset_angle = Point(0, 0).get_angle(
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
        return {i: PlacedPiece(j[0].x, j[0].y, j[1]) for (i, j) in self.result.items()}
