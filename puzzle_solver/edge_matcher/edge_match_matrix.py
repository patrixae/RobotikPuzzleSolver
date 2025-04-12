from typing import Iterator, TypeAlias, Callable
from puzzle_solver.model import Edge, EdgeType, Puzzle

EdgeMatchMatrix: TypeAlias = list[list[float]]


class EdgeMatchMatrixes:
    def __init__(
        self,
        edge_matcher: Callable[[Edge, Edge], float],
        frame: list[Edge],
        inner: list[Edge],
    ):
        self.__matcher = edge_matcher
        self.inner: EdgeMatchMatrix = compute_match_matrix(self.__matcher, inner)
        self.frame: EdgeMatchMatrix = compute_match_matrix(self.__matcher, frame)

    def __iter__(self) -> Iterator[EdgeMatchMatrix]:
        yield self.inner
        yield self.frame


def compute_match_matrix(
    matcher: Callable[[Edge, Edge], float], edges: list[Edge]
) -> EdgeMatchMatrix:
    matrix: EdgeMatchMatrix = []
    for i, edge1 in enumerate(edges):
        row: list[float] = []
        for j, edge2 in enumerate(edges):
            if i == j:
                row.append(0)
            else:
                row.append(matcher(edge1, edge2))
        matrix.append(row)
    return matrix


def create_edge_match_matrixes(
    edge_matcher: Callable[[Edge, Edge], float], puzzle: Puzzle
) -> EdgeMatchMatrixes:
    inner: list[Edge] = []
    frame: list[Edge] = []

    frame_pieces: int = 0
    for piece in puzzle:
        borders = 0
        for i, edge in enumerate(piece):
            if edge.type == EdgeType.OUTER:
                borders |= 1 << i  # set bit at pos

        if borders:
            frame_pieces += 1
            bit_count = bin(borders).count("1")  # count marked frame edges

            if bit_count == 1:  # single frame edge
                idx = next(k for k in range(4) if (borders & (1 << k)) != 0)
                opposite = (piece.edges * 2)[idx + 2]
                inner.append(opposite)
                frame += piece.edges[:idx] + piece.edges[idx + 1 :]
            elif bit_count == 2:  # two frame edges
                frame += piece.edges
            else:  # 3+ frame
                raise TypeError("Piece with more than two frame borders")
        else:  # No frame edges -> all inner
            inner += piece.edges
    return EdgeMatchMatrixes(edge_matcher, frame, inner)
