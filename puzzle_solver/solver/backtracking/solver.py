from copy import deepcopy
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.piece_matcher import PieceContext, PieceMatcher, PieceMatchResult
from puzzle_solver.solver.backtracking import backtracking
from puzzle_solver.solver.exceptions import NoSolutionError
from puzzle_solver.solver.puzzle_context import PuzzleContext


class Solver:
    def __init__(
        self,
        frame_piece_matcher: PieceMatcher,
        inner_piece_matcher: PieceMatcher,
        puzzle: Puzzle,
        straight_edge: Edge,
    ):
        self.frame_piece_matcher = frame_piece_matcher
        self.inner_piece_matcher = inner_piece_matcher
        self.puzzle = puzzle
        self.ctx = PuzzleContext(len(puzzle))
        self.straight_edge = straight_edge
        self.x, self.y = 0, 0

    def solve(self) -> list[list[PuzzlePiece]]:
        FrameSolver(self.frame_piece_matcher, self.puzzle, self.ctx, self.straight_edge).solve()
        InnerSolver(self.inner_piece_matcher, self.puzzle, self.ctx, self.straight_edge).solve()
        return self.ctx.to_list()


class BaseSolver:
    def __init__(self, puzzle: Puzzle, ctx: PuzzleContext):
        self.puzzle = puzzle
        self.ctx = ctx
        self.x, self.y = 0, 0
        self.root: backtracking.Node

    def clean_matches(self, matches: list[PieceMatchResult]) -> list[PieceMatchResult | None]:
        # OPTIMIZATION: add this to the mock piece matcher
        # currently the piece matcher does not know which pieces are already placed
        # provide it with puzzle_context (move it into model/?)
        # OPTIMIZATION: remove unneccessary in bounds check for inner solver
        placed = self.ctx.contained_pieces()
        if not self.in_bounds():
            return [None]
        return [m if m.probability > 0.1 and m.id not in placed else None for m in matches]

    def update_ctx(self, node: backtracking.Node) -> None:
        # OPTIMIZATION: only build complete context once done
        #   -> Solve issue with memory of placed corners
        #       - I could backtrack once, and get direction -> infer from here
        # OPTIMIZATION: Remove unnecessary update_corners_placed for inner solver
        piece = deepcopy(self.puzzle.get_piece(node.piece_id))
        piece.rotate_n_times(node.orientation)
        self.ctx.remove_piece_at(node.coord.x, node.coord.y)
        self.ctx.add_piece_at(piece, node.coord.x, node.coord.y)
        if node.parent:
            self.update_corners_placed(node)
            self.update_ctx(node.parent)

    def update_corners_placed(self, node: backtracking.Node) -> None:
        pass

    def in_bounds(self) -> bool:
        return (self.x < self.ctx.max_side_length) and (self.y < self.ctx.max_side_length)

    def add_nodes(
        self, node: backtracking.Node, possible_matches: list[PieceMatchResult | None]
    ) -> None:
        # OPTIMIZATION: we could remove the need to store x,y by retracing our movement
        # not sure though if this would be an improvement...
        node.children = [
            (
                backtracking.Node(
                    node,
                    node.depth + 1,
                    backtracking.PieceAttributes(
                        m.id,
                        m.probability,
                        m.piece_orientation,
                        self.x,
                        self.y,
                    ),
                )
                if m
                else None
            )
            for m in possible_matches
        ]


class InnerSolver(BaseSolver):
    def __init__(
        self,
        piece_matcher: PieceMatcher,
        puzzle: Puzzle,
        ctx: PuzzleContext,
        straight_edge: Edge,
    ):
        super().__init__(puzzle, ctx)
        self.piece_matcher = piece_matcher
        self.straight_edge = straight_edge
        self.x, self.y = 0, 1
        self.depth_till_done = self.calculate_solving_depth()

    def calculate_solving_depth(self) -> int:
        g = self.ctx.to_list()
        return max(0, len(g[0]) - 2) * max(0, len(g) - 2)

    def get_context(self) -> PieceContext:
        # We go left to right, when border reached we go up an back left
        self.x += 1
        if self.ctx.piece_at(self.x, self.y):
            self.y += 1
            self.x = 1
        return self.ctx.get_context(self.x, self.y)

    def solve_recursive(self, node: backtracking.Node, depth: int) -> None:
        piece_context = self.get_context()
        possible_matches = self.piece_matcher.match_piece(piece_context)
        pruned_matches = self.clean_matches(possible_matches)
        self.add_nodes(node, pruned_matches)

        best_node = backtracking.find_best(self.root)
        if not best_node:
            raise NoSolutionError
        depth = best_node.depth

        self.update_ctx(best_node)

        if depth < self.depth_till_done:
            self.solve_recursive(best_node, depth + 1)
        # last position to match reached

    def solve(self) -> list[list[PuzzlePiece]]:
        depth = 0
        first_piece = self.ctx.context[1][0]
        assert first_piece  # useless, mypy
        first_piece_attr = backtracking.PieceAttributes(
            first_piece.id,
            0,
            0,
            self.x,
            self.y,
        )
        self.root = backtracking.Node(None, depth, first_piece_attr)
        self.solve_recursive(self.root, depth + 1)
        return self.ctx.to_list()


class FrameSolver(BaseSolver):
    _MOVES = [
        (1, 0, "bottom_edge"),  # place to the right
        (0, 1, "right_edge"),  # place below
        (-1, 0, "top_edge"),  # place to the left
        (0, -1, "left_edge"),  # place above
    ]

    def __init__(
        self,
        piece_matcher: PieceMatcher,
        puzzle: Puzzle,
        ctx: PuzzleContext,
        straight_edge: Edge,
    ):
        super().__init__(puzzle, ctx)
        self.piece_matcher = piece_matcher
        self.corner_pieces: list[PuzzlePiece] = self.get_corner_pieces()
        self.__edge_counter = 0
        self.x, self.y = 0, 0
        self.straight_edge = straight_edge

    def get_corner_pieces(self) -> list[PuzzlePiece]:
        return [
            piece
            for piece in self.puzzle
            if sum(edge.type == EdgeType.OUTER for edge in piece) == 2
        ]

    def piece_is_corner(self, piece: PuzzlePiece) -> bool:
        return sum(edge.type == EdgeType.OUTER for edge in piece) == 2

    def update_corners_placed(self, node: backtracking.Node) -> None:
        if self.piece_is_corner(self.puzzle.get_piece(node.piece_id)):
            self.__edge_counter += 1

    def get_context(self) -> PieceContext:
        dx, dy, attr = self._MOVES[self.__edge_counter]
        self.x += dx
        self.y += dy
        if self.x < 0 or self.y < 0:
            raise ValueError(f"Negative coordinates ({self.x},{self.y})")
        pc = self.ctx.get_context(self.x, self.y)
        setattr(pc, attr, self.straight_edge)
        return pc

    def rotate_first_piece(self, piece: PuzzlePiece) -> None:
        while (
            piece.bottom_edge.type is not EdgeType.OUTER
            and piece.left_edge.type is not EdgeType.OUTER
        ):
            piece.rotate_edges()

    def solve_recursive(self, node: backtracking.Node, depth: int) -> None:
        piece_context = self.get_context()
        possible_matches = self.piece_matcher.match_piece(piece_context)
        pruned_matches = self.clean_matches(possible_matches)
        self.add_nodes(node, pruned_matches)

        best_node = backtracking.find_best(self.root)
        if not best_node:
            raise NoSolutionError
        depth = best_node.depth

        self.__edge_counter = 0  # Reset and recount edges
        self.update_ctx(best_node)

        if self.x != 0 or self.y != 1:
            self.solve_recursive(best_node, depth + 1)
        # last position to match reached

    def solve(self) -> list[list[PuzzlePiece]]:
        depth = 0
        first_piece = self.corner_pieces.pop(0)
        self.rotate_first_piece(first_piece)  # Rotate until bottom and left are OUTER

        first_piece_attr = backtracking.PieceAttributes(first_piece.id, 0, 0, self.x, self.y)
        self.root = backtracking.Node(None, depth, first_piece_attr)
        self.ctx.add_piece_at(first_piece, self.x, self.y)

        node = self.root
        self.solve_recursive(node, depth + 1)
        return self.ctx.to_list()
