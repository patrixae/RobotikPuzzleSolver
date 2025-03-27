from pydantic import BaseModel, Field
from typing import Dict, OrderedDict
from collections import OrderedDict


class Point(BaseModel):
    x: int = Field(..., description="X-coordinate of the point on the edge")
    y: int = Field(..., description="Y-coordinate of the point on the edge")
    r: int = Field(..., description="Red color value at the given X-coordinate and Y-coordinate")
    g: int = Field(..., description="Green color value at the given X-coordinate and Y-coordinate")
    b: int = Field(..., description="Blue color value at the given X-coordinate and Y-coordinate")

    def __eq__(self, other):
        if not isinstance(other, Point):
            return False
        return (self.x, self.y, self.r, self.g, self.b) == (other.x, other.y, other.r, other.g, other.b)

    def __hash__(self):
        return hash((self.x, self.y, self.r, self.g, self.b))


class Edge(BaseModel):
    label: str = Field(..., description="Label describing the edge position at the piece (Top, Right, Bottom, Left)")
    amount_points: int = Field(..., description="Number of points along this edge")
    points: Dict[int, Point] = Field(..., description="Ordered dictionary mapping point IDs"
                                                      " to their coordinates and color values")


class Piece(BaseModel):
    id: int = Field(..., description="Unique identifier for the piece")
    filename: str = Field(..., description="Filename of the corresponding PNG of the piece")
    edges: Dict[str, Edge] = Field(..., description="Dictionary containing four edges, each with its respective points")


if __name__ == '__main__':
    # Example usage:
    data = {
        "id": 1,
        "filename": "test.png",
        "edges": {
            "Top Edge": {
                "is_bulge": True,
                "label": "Top Edge",
                "amount_points": 2,
                "points": OrderedDict({
                    0: {"x": 0, "y": 0, "r": 0, "g": 0, "b": 0},
                    1: {"x": 1, "y": 1, "r": 1, "g": 1, "b": 1}
                })
            },
            "Right Edge": {
                "label": "Right Edge",
                "is_bulge": True,
                "amount_points": 2,
                "points": OrderedDict({
                    0: {"x": 0, "y": 0, "r": 0, "g": 0, "b": 0},
                    1: {"x": 1, "y": 1, "r": 1, "g": 1, "b": 1}
                })
            },
            "Bottom Edge": {
                "label": "Bottom Edge",
                "is_bulge": True,
                "amount_points": 2,
                "points": OrderedDict({
                    0: {"x": 0, "y": 0, "r": 0, "g": 0, "b": 0},
                    1: {"x": 1, "y": 1, "r": 1, "g": 1, "b": 1}
                })
            },
            "Left Edge": {
                "label": "Left Edge",
                "is_bulge": True,
                "amount_points": 2,
                "points": OrderedDict({
                    0: {"x": 0, "y": 0, "r": 0, "g": 0, "b": 0},
                    1: {"x": 1, "y": 1, "r": 1, "g": 1, "b": 1}
                })
            }
        }
    }

    piece = Piece(**data)
    print(piece)
