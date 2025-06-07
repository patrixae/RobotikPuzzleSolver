from typing import Optional, Sequence

import numpy as np
import matplotlib.pyplot as plt
from numpy.typing import NDArray
from munkres import Munkres

from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.model.puzzle_piece import PuzzlePiece
from puzzle_solver.solver.auxiliary.dimensions import calculate_dimensions
from puzzle_solver.solver.auxiliary.directory import reset_directory


class PieceAssignment:
    def __init__(self, plt_dir: str) -> None:
        self.plt_dir = plt_dir
        reset_directory(plt_dir)

    def assign_pieces(
        self, puzzle: Puzzle, solved_positions: NDArray[np.float64]
    ) -> list[list[PuzzlePiece]]:
        m = Munkres()
        w, h = calculate_dimensions(puzzle)

        optimal_grid = calculate_optimal_grid(w, h)  # todo js switch
        aligned_positions = align_positions(solved_positions)
        self.__plt_points(aligned_positions, "aligned_positions")

        cost = self.__calculate_assignment_cost(optimal_grid, aligned_positions)
        indexes = m.compute(cost)  # type: ignore
        self.__plt_assignment(aligned_positions, optimal_grid, indexes)

        return construct_puzzle((w, h), puzzle, indexes)

    def __calculate_assignment_cost(
        self, optimal_grid: NDArray[np.float64], aligned_positions: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        diff = aligned_positions[:, np.newaxis, :] - optimal_grid[np.newaxis, :, :]
        return np.linalg.norm(diff, axis=-1)

    def __plt_points(self, points: NDArray[np.float64], name: str) -> None:
        fig, ax = plt.subplots()
        ax.scatter(points[:, 0], points[:, 1])
        fig.savefig(f"{self.plt_dir}/{name}", dpi=1000)
        plt.close(fig)

    def __plt_assignment(
        self,
        aligned_positions: NDArray[np.float64],
        optimal_grid: NDArray[np.float64],
        indexes: Sequence[tuple[int, int]],
    ) -> None:
        fig, ax = plt.subplots()
        for assing_v, to_v in indexes:
            ax.arrow(
                aligned_positions[assing_v][0],
                aligned_positions[assing_v][1],
                optimal_grid[to_v][0] - aligned_positions[assing_v][0],
                optimal_grid[to_v][1] - aligned_positions[assing_v][1],
                head_width=0.1,
                color="green",
            )
        ax.scatter(aligned_positions[:, 0], aligned_positions[:, 1])
        fig.savefig(f"{self.plt_dir}/assignment.png", dpi=1000)


def align_positions(points: NDArray[np.float64]) -> NDArray[np.float64]:
    centered = points - np.mean(points, axis=0)
    cov = np.cov(centered.T)
    eigvals, eigvecs = np.linalg.eigh(cov)
    order = np.argsort(eigvals)[::-1]
    eigvecs = eigvecs[:, order]

    rotation_matrix = eigvecs.T
    rotated_back = centered @ rotation_matrix.T
    return rotated_back + np.abs(rotated_back.min(axis=0))


def calculate_optimal_grid(rows: int, cols: int) -> NDArray[np.float64]:
    optimal_grid = []
    for i in range(rows * cols):
        r, c = divmod(i, cols)
        optimal_grid.append([r, c])

    return np.array(optimal_grid)


def __assert_piece(piece: Optional[PuzzlePiece]) -> PuzzlePiece:
    if not isinstance(piece, PuzzlePiece):
        raise ValueError("Invalid puzzle piece found during reconstruction.")
    return piece


def construct_puzzle(
    dimensions: tuple[int, int], puzzle: Puzzle, indexes: Sequence[tuple[int, int]]
) -> list[list[PuzzlePiece]]:
    w, h = dimensions
    solved: list[list[Optional[PuzzlePiece]]] = [[None for _ in range(w)] for _ in range(h)]
    for assing_v, to_v in indexes:
        r, c = divmod(to_v, w)
        solved[r][c] = puzzle.pieces[assing_v]
    return [[__assert_piece(piece) for piece in row] for row in solved]
