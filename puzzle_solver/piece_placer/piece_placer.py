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
    def _formulate_point_to_point_constraint(a: Point, b: Point) -> tuple[np.ndarray, float]:
        """
        Generates a constraint to minimize the distance between two corners. It must be placed at 
        the right offset in the global constraint matrix. The constraint is formulated as a linear equation.

        These constraints derive from the manhattan distance between the two points and a linearlized
        rotation matrix. 

        Returns:
            constraint: The constraint vector for the edge to edge constraint (must be inserted in the constraint matrix)
            epsilon: The epsilon value for the constraint (must be inserted in the epsilon vector)

        """
        constraint = np.array([
            1,                  # A_x
            1,                  # A_y
            a.x - a.y,          # A_angle  
            -1,                 # B_x 
            -1,                 # B_y
            b.y - b.x,          # B_angle
        ])

        epsilon = -a.x - b.x - a.y - b.y # epsilon

        return constraint, epsilon

    def generate_piece_positions(self, solved_puzzle: list[list[PuzzlePiece]]) -> dict[str, PlacedPiece]:
        self.vertical_pieces_count = len(solved_puzzle)
        self.horizontal_pieces_count = len(solved_puzzle[0])

        constraints = self._init_constraint_matrix()
        epsilons = np.zeros(constraints.shape[0])

        # for placing the constraints at the right position in the matrix
        def _insert_constraint(constraint, epsilon, last_constraint_number):
            last_constraint_number += 1 # move to current constraint
            constraint_matrix_index = last_constraint_number * 3  # calculates offset for stride 3

            epsilons[last_constraint_number] = epsilon
            constraints[last_constraint_number, constraint_matrix_index:constraint_matrix_index+6] = constraint
            
            return last_constraint_number
        

        # to fill the constraint matrix and epsilon vector
        last_constraint_number = -1

        # step through rows and add horizontal constraints
        for row in range(self.vertical_pieces_count - 1):
            for i in range(1, self.horizontal_pieces_count - 1):

                # neighboring pieces (horizontal)
                piece_a = solved_puzzle[row][i]
                piece_b = solved_puzzle[row][i + 1]

                # get the edge pairs
                edge_a = piece_a.right_edge
                edge_b = piece_b.left_edge

                # extract corners
                a_upper_corner = edge_a.points[0]
                a_lower_corner = edge_a.points[1]
                b_upper_corner = edge_b.points[0]
                b_lower_corner = edge_b.points[1]
                
                # formulate the constraint for the first edge pair
                constraint_1, epsilon_1 = LinearPiecePlacer._formulate_point_to_point_constraint(a_upper_corner, b_upper_corner)
                constraint_2, epsilon_2 = LinearPiecePlacer._formulate_point_to_point_constraint(a_lower_corner, b_lower_corner)

                # insert constraint for upper corner
                last_constraint_number = _insert_constraint(constraint_1, epsilon_1, last_constraint_number)
                last_constraint_number = _insert_constraint(constraint_2, epsilon_2, last_constraint_number)


        # step through columns and add vertical constraints
        for column in range(self.horizontal_pieces_count - 1):
            for i in range(1, self.vertical_pieces_count - 1):

                # neighboring pieces (vertical)
                piece_a = solved_puzzle[i][column]
                piece_b = solved_puzzle[i + 1][column]

                # get the edge pairs
                edge_a = piece_a.bottom_edge
                edge_b = piece_b.top_edge

                # extract corners
                a_upper_corner = edge_a.points[0]
                a_lower_corner = edge_a.points[1]
                b_upper_corner = edge_b.points[0]
                b_lower_corner = edge_b.points[1]

                # formulate the constraint for the first edge pair
                constraint_1, epsilon_1 = LinearPiecePlacer._formulate_point_to_point_constraint(a_upper_corner, b_upper_corner)
                constraint_2, epsilon_2 = LinearPiecePlacer._formulate_point_to_point_constraint(a_lower_corner, b_lower_corner)

                # insert constraint for upper corner
                last_constraint_number = _insert_constraint(constraint_1, epsilon_1, last_constraint_number)
                last_constraint_number = _insert_constraint(constraint_2, epsilon_2, last_constraint_number)

        # after all constraints have been added, we can solve
        v, *_ = np.linalg.lstsq(constraints, epsilons, rcond=None)
        # iterate over our result vector and snatch everything we need
        for i, piece in enumerate(self.unsorted_pieces):
            x = v[i * 3]
            y = v[i * 3 + 1]
            angle = v[i * 3 + 2]
            self.result[piece.id] = (Point(x, y), angle)
            
        return self.result
                

    def _init_constraint_matrix(self) -> np.ndarray:
        # width of the matrix (= number of parameters)
        param_count = len(self.unsorted_pieces) * 3 # x, y, angle

        # height of the matrix (= number of constraints)
        constraint_count = 4 * (self.vertical_pieces_count - 1) * (self.horizontal_pieces_count - 1) # distances between pieces
        constraint_count += 1 # distance to the origin of lower left piece
        # add more here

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
