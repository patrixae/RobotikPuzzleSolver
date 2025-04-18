from copy import deepcopy
from typing import TypeAlias, Optional
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.piece_matcher import PieceContext, PieceMatcher, PieceMatchResult

SolvedPuzzle: TypeAlias = list[list[PuzzlePiece]]


class NoSolutionError(Exception):
    def __init__(self) -> None:
        super().__init__("No solution found")


class BottomUpSolver:
    """
    BottomUpSolver

    This class will solve the puzzle starting with the first row and then iteratively
    building rows on top
    """

    def __init__(self, piece_matcher: PieceMatcher, puzzle: Puzzle, straight_edge: Edge):
        self.puzzle = puzzle
        self.piece_matcher = piece_matcher
        self.solved: list[list[Optional[PuzzlePiece]]] = []
        self.alternative_probabilities: list[float] = []
        self.straight_edge = straight_edge

    def solve(self) -> list[list[PuzzlePiece]]:
        self.solve_recursive(0, 0)
        solved_asserted: list[list[PuzzlePiece]] = []
        for solved_row in self.solved:
            solved_row_asserted: list[PuzzlePiece] = []
            for solved_piece in solved_row:
                if solved_piece is None:
                    print(self.solved)
                    raise NoSolutionError()
                solved_row_asserted.append(solved_piece)
            solved_asserted.append(solved_row_asserted)
        return solved_asserted

    def solve_recursive(self, x: int, y: int) -> bool:
        """returns true when a solution was found otherwise false"""
        context = self.build_context(x, y)
        best_matches = self.match_piece(context)

        for i, best_match in enumerate(best_matches):
            self.insert_piece_at(best_match, x, y)

            # what would be the next best match...
            alternate_probability = (
                best_matches[i + 1].probability if i < len(best_matches) - 1 else 0
            )
            self.alternative_probabilities.append(alternate_probability)

            is_last_piece = (x + 1) * (y + 1) == len(self.puzzle.pieces)
            next_x, next_y = self.get_next_index_to_solve()
            if is_last_piece or self.solve_recursive(next_x, next_y):
                return True

            # failed to resolve prepare for next iteration
            self.alternative_probabilities.pop()
            self.solved[x][y] = None

            print(f"alternative probs: {self.alternative_probabilities}")

            continue_down_this_vertex = alternate_probability != max(self.alternative_probabilities, default=0)
            if continue_down_this_vertex:
                # not the best alternative path return to best alternative
                return False
        return False

    def get_next_index_to_solve(self) -> tuple[int, int]:
        # todo here can be a lot memoized
        max_prob: float = 0
        next_pos: Optional[tuple[int, int]] = None
        for x, row in enumerate(self.solved):
            for y in range(len(row)):
                is_piece_to_right = y < len(row) - 1 and row[y + 1] is not None
                if not is_piece_to_right:
                    p = self.get_best_probability_at(x, y + 1)
                    if p > max_prob:
                        max_prob = p
                        next_pos = (x, y + 1)
                row_above = self.solved[x + 1] if x < len(self.solved) - 1 else None
                is_piece_above = (
                    row_above[y] is not None
                    if row_above is not None and y < len(row_above)
                    else False
                )
                if not is_piece_above:
                    p = self.get_best_probability_at(x + 1, y)
                    if p > max_prob:
                        max_prob = p
                        next_pos = (x + 1, y)

        return next_pos if next_pos is not None else (0, 0)

    def get_best_probability_at(self, x: int, y: int) -> float:
        ctx = self.build_context(x, y)
        matches = self.match_piece(ctx)
        if y > 0 and ctx.left_edge and ctx.left_edge.type == EdgeType.OUTER:
            # trying to add a piece to a piece on the right border
            return 0
        if x > 0 and ctx.bottom_edge and ctx.bottom_edge == EdgeType.OUTER:
            # trying to add an piece to a piece on the top border
            return 0
        if not matches:
            return 0
        return max(m.probability for m in matches)

    def match_piece(self, ctx: PieceContext) -> list[PieceMatchResult]:
        # todo think about ignoring the picked pieces in the piece matcher
        picked_ids = {piece.id for row in self.solved for piece in row if piece is not None}

        matches: list[PieceMatchResult] = self.piece_matcher.match_piece(ctx)
        matches = [match for match in matches if match.id not in picked_ids]
        return matches

    def insert_piece_at(self, match_result: PieceMatchResult, x: int, y: int) -> None:
        piece = deepcopy(self.puzzle.get_piece(match_result.id))
        piece.rotate_n_times(match_result.piece_orientation)
        while len(self.solved) <= x:
            self.solved.append([])
        while len(self.solved[x]) <= y:
            self.solved[x].append(None)
        self.solved[x][y] = piece

    def build_context(self, x: int, y: int) -> PieceContext:
        top_piece = (
            self.solved[x + 1][y]
            if x < len(self.solved) - 1 and y < len(self.solved[x + 1])
            else None
        )
        right_piece = (
            self.solved[x][y + 1] if x < len(self.solved) and y < len(self.solved[x]) - 1 else None
        )
        bottom_piece = (
            self.solved[x - 1][y]
            if x - 1 < len(self.solved) and x - 1 >= 0 and y < len(self.solved[x - 1])
            else None
        )
        left_piece = (
            self.solved[x][y - 1]
            if x < len(self.solved) and y - 1 < len(self.solved[x]) and y - 1 >= 0
            else None
        )

        top_edge = top_piece.bottom_edge if top_piece else None
        right_edge = right_piece.left_edge if right_piece else None
        bottom_edge = bottom_piece.top_edge if bottom_piece else None
        left_edge = left_piece.right_edge if left_piece else None

        if x == 0:
            bottom_edge = self.straight_edge

        if y == 0:
            left_edge = self.straight_edge

        return PieceContext(top_edge, right_edge, bottom_edge, left_edge)
