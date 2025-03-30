from dataclasses import dataclass
import math

@dataclass
class Point:
    x: float
    y: float

    def __sub__(self, other: "Point")->"Point":
        return Point(self.x -other.x, self.y- other.y)

    def length(self)->float:
        return math.sqrt(math.pow(self.x, 2) + math.pow(self.y, 2))

# TODO: Make this a class function
def rotate_point(p1: Point, center: Point, angle: float) -> Point:
    cos_theta = math.cos(angle)
    sin_theta = math.sin(angle)

    # Translate point to origin
    dx = p1.x - center.x
    dy = p1.y - center.y

    # Rotate around origin
    x_new = cos_theta * dx - sin_theta * dy + center.x
    y_new = sin_theta * dx + cos_theta * dy + center.y

    return Point(x_new, y_new)

# TODO: Make this a class function
def get_length_between(p1: Point, p2: Point) -> float:
    return math.sqrt(math.pow(p1.x - p2.x, 2) + math.pow(p1.y - p2.y, 2))

# TODO: Make this a class function
def get_angle(p1: Point, p2: Point) -> float:
    return math.atan2(p2.y - p1.y, p2.x - p1.x)
