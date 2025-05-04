from typing import TypeAlias, Literal

EdgeIndex: TypeAlias = Literal[0, 1, 2, 3]


def to_edge_index(value: int) -> EdgeIndex:
    if value in (0, 1, 2, 3):
        return value  # type: ignore
    raise ValueError(f"{value} is not a valid edge index")
