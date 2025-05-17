from copy import deepcopy
from abc import abstractmethod, ABC
from puzzle_solver.model import Puzzle
from puzzle_solver.piece_matcher.piece_context import PieceContext
from puzzle_solver.piece_matcher.piece_match_result import PieceMatchResult
from puzzle_solver.piece_matcher.piece_matcher import PieceMatcher
from puzzle_solver.solver.backtracking import backtracking
from puzzle_solver.solver.exceptions import NoSolutionError
from puzzle_solver.solver.puzzle_context import PuzzleContext


class BaseSolver(ABC):
    def __init__(self, puzzle: Puzzle, ctx: PuzzleContext, piece_matcher: PieceMatcher):
        self.puzzle = puzzle
        self.piece_matcher = piece_matcher
        self.ctx = ctx
        self.x, self.y = 0, 0
        self.root: backtracking.Node

    def clean_matches(self, matches: list[PieceMatchResult]) -> list[PieceMatchResult | None]:
        """Filter matches"""
        # OPTIMIZATION: add this to the mock piece matcher
        # currently the piece matcher does not know which pieces are already placed
        # provide it with puzzle_context (move it into model/?)
        # OPTIMIZATION: remove unnecessary in bounds check for inner solver
        placed = self.ctx.contained_pieces()
        if not self.is_in_bounds():
            return [None]
        return [m if m.probability > 0.25 and m.id not in placed else None for m in matches]

    def update_ctx_recursive(self, node: backtracking.Node) -> None:
        """Go trough tree and fill in the whole context"""
        piece = deepcopy(self.puzzle.get_piece(node.piece_id))
        piece.rotate_n_times(node.orientation)
        self.ctx.set_piece_at(piece, node.x, node.y)
        if node.parent:
            self.update_ctx_recursive(node.parent)

    def update_ctx(self, node: backtracking.Node) -> None:
        self.ctx.clear()
        self.update_ctx_recursive(node)

    def is_in_bounds(self) -> bool:
        return (self.x < self.ctx.max_side_length) and (self.y < self.ctx.max_side_length)

    def add_nodes(
        self, node: backtracking.Node, possible_matches: list[PieceMatchResult | None]
    ) -> None:
        # OPTIMIZATION: we could remove the need to store x,y by retracing our movement
        # not sure though if this would be an improvement...
        for m in possible_matches:
            new_node = None
            if m:
                new_node = backtracking.Node(
                    parent=node, 
                    depth=node.depth + 1, 
                    piece_id=m.id, 
                    probability=m.probability, 
                    orientation=m.piece_orientation, 
                    x=self.x, 
                    y=self.y
                )

            node.children.append(new_node)

    @abstractmethod
    def solved(self, _depth: int = 0) -> bool: ...

    @abstractmethod
    def next_context(self) -> PieceContext: ...

    def backtrack(self) -> backtracking.Node:
        """Current path is bad, look for a better one"""
        node = backtracking.find_best(self.root)  # type: ignore
        if not node:
            raise NoSolutionError
        self.update_ctx(node)
        return node

    def solve_iterative(self, node: backtracking.Node) -> None:
        """Main solving function, solve the puzzle"""
        while True:
            print(f"Current depth: {node.depth}")
            piece_context = self.next_context()
            possible_matches = self.piece_matcher.match_piece(piece_context)
            print([m.probability for m in possible_matches])
            pruned_matches = self.clean_matches(possible_matches)
            self.add_nodes(node, pruned_matches)

            children = [(i, child) for i, child in enumerate(node.children) if child is not None]
            if children:
                node_idx, next_node = max(children, key=lambda x: x[1].probability)
                try:
                    self.update_ctx(next_node)
                except NoSolutionError:
                    node.children[node_idx] = None 
                    next_node = self.backtrack()
            else:
                next_node = self.backtrack()
            node = next_node

            if self.solved(node.depth):
                break

        self.update_ctx_recursive(node)
