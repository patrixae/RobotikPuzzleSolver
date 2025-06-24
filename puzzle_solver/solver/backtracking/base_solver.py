import os
from copy import deepcopy
from abc import abstractmethod, ABC
from typing import Optional
from puzzle_solver.model import Puzzle
from puzzle_solver.piece_matcher.piece_context import PieceContext
from puzzle_solver.piece_matcher.piece_match_result import PieceMatchResult
from puzzle_solver.piece_matcher.piece_matcher import PieceMatcher
from puzzle_solver.solver.backtracking import backtracking
from puzzle_solver.solver.backtracking.backtracking import NoSolutionError
from puzzle_solver.solver.puzzle_context import PuzzleContext


class BaseSolver(ABC):
    def __init__(self, puzzle: Puzzle, ctx: PuzzleContext, piece_matcher: PieceMatcher):
        self.puzzle = puzzle
        self.piece_matcher = piece_matcher
        self.ctx = ctx
        self.x, self.y = 0, 0
        self.root: backtracking.Node

    @abstractmethod
    def solved(self, _depth: int = 0) -> bool:
        """check weather or not the puzzle has been solved"""

    @abstractmethod
    def step(self, node: backtracking.Node) -> None:
        """
        iterates to the next position

        Raises:
            NoSolutionError: the puzzle cannot be solved in the current context.
        """

    def reset(self) -> None:
        """called when the backtracking is initiated"""
        self.x, self.y = 0, 0

    def get_context(self) -> PieceContext:
        return self.ctx.get_context(self.x, self.y)

    def solve_iterative(self, initial_node: backtracking.Node) -> None:
        """Main solving function, solve the puzzle"""
        node: backtracking.Node = initial_node
        while node is not None and not self.solved(node.depth):
            try:
                self._set_context(node.get_ancestry())
                end_node = self._solve_path(node)
                tree_base = end_node.get_ancestry()[-7]  # solve the complete tree with height 7
                self._solve_tree(tree_base)
                base_of_best_path = self.__find_best_path(tree_base, end_node)
                self._set_context(base_of_best_path.get_ancestry())
                self._visualize()
                break  # found solution
            except NoSolutionError as e:
                self._invalidate_node(e.node)
            node = backtracking.find_best(self.root)  # type: ignore
            if node == initial_node and all(child is None for child in node.children):
                raise NoSolutionError(node)

    def _solve_tree(self, base: backtracking.Node) -> None:
        try:
            self._set_context(base.get_ancestry())
            if self.solved(base.depth):
                return
            self._visualize()
            matches = self._get_matches()
            self._add_nodes(base, matches)
            for child in base.children:
                if child is not None:
                    self._solve_tree(child)
        except NoSolutionError:
            # do nothing end of this path has been found
            pass

    def __find_best_path(
        self, base: backtracking.Node, end_node: backtracking.Node
    ) -> backtracking.Node:
        best_probability: float = 0.0
        best_node: Optional[backtracking.Node] = None

        def traverse(
            node: backtracking.Node,
        ) -> None:
            nonlocal best_probability, best_node
            if (
                node.depth == end_node.depth
                and len(node.children) == 0
                and node.probability > best_probability
            ):
                best_probability = node.probability
                best_node = node
                print(f"new best node: {node.piece_id}")
            for child in node.children:
                assert child is not None
                traverse(child)

        traverse(base)
        assert best_node is not None
        return best_node

    def _solve_path(self, node: backtracking.Node) -> backtracking.Node:
        """
        Returns:
            the final node in the solve path
        """
        current_node = node
        while not self.solved(current_node.depth):
            possible_matches = self._get_matches()
            self._add_nodes(current_node, possible_matches)
            children = [
                (i, child) for i, child in enumerate(current_node.children) if child is not None
            ]

            if len(children) == 0:
                raise NoSolutionError(current_node)

            _, next_node = max(children, key=lambda x: x[1].probability)
            self._append_node(next_node)
            current_node = next_node
            self._visualize()
        return current_node

    def _get_matches(self) -> list[PieceMatchResult]:
        piece_context = self.get_context()
        possible_matches = self.piece_matcher.match_piece(piece_context)
        return self._clean_matches(possible_matches)

    def _invalidate_node(self, node: backtracking.Node) -> None:
        if node.parent is None:
            return
        node_idx = node.parent.children.index(node)
        node.parent.children[node_idx] = None
        if all(child is None for child in node.children):
            self._invalidate_node(node.parent)

    def _clean_matches(self, matches: list[PieceMatchResult]) -> list[PieceMatchResult]:
        """Filter matches"""
        # OPTIMIZATION: add this to the mock piece matcher
        # currently the piece matcher does not know which pieces are already placed
        # provide it with puzzle_context (move it into model/?)
        # OPTIMIZATION: remove unnecessary in bounds check for inner solver
        placed = self.ctx.contained_pieces()
        return [m for m in matches if m.probability > 0.25 and m.id not in placed]

    def _append_node(self, node: backtracking.Node) -> None:
        piece = deepcopy(self.puzzle.get_piece(node.piece_id))
        piece.rotate_n_times(node.orientation)
        self.ctx.set_piece_at(piece, self.x, self.y)
        self.step(node)

    def _visualize(self) -> None:
        if os.getenv("SOLVER_VISUALIZE_GUI", None):
            self.ctx.draw()
        if os.getenv("SOLVER_VISUALIZE", None):
            self.ctx.pretty_print_2d()

    def _set_context(self, ancestry: list[backtracking.Node]) -> None:
        self.reset()
        self.ctx.clear()
        for node in ancestry:
            self._append_node(node)

    def _add_nodes(self, node: backtracking.Node, possible_matches: list[PieceMatchResult]) -> None:
        # min_prob = min(probability.probability for probability in possible_matches)
        # max_prob = max(probability.probability for probability in possible_matches)
        # prob_diff = max_prob - min_prob
        # max_new_prob = 1-prob_diff
        # def calc(probability:float)->float:
        #     diff_to_max = max_prob-probability
        #     diff_to_max_normalized = diff_to_max/prob_diff
        #     prop_to_origin = (1- diff_to_max_normalized)*max_new_prob*0.0 + probability
        #     return prop_to_origin

        for m in possible_matches:
            if m:
                new_node = backtracking.Node(
                    parent=node,
                    depth=node.depth + 1,
                    piece_id=m.id,
                    probability=m.probability,  # calc(m.probability),
                    orientation=m.piece_orientation,
                )
                node.children.append(new_node)
