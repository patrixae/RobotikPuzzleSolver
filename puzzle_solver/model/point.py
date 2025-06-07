from dataclasses import dataclass
import math


@dataclass
class Point:
    x: float
    y: float

    def __sub__(self, other: "Point") -> "Point":
        return Point(self.x - other.x, self.y - other.y)

    def length(self) -> float:
        """Return the distance from the origin Point"""
        return math.sqrt(math.pow(self.x, 2) + math.pow(self.y, 2))

    def rotate_point(self, center: "Point", angle: float) -> None:
        """Rotate the point around another Point"""
        cos_theta = math.cos(angle)
        sin_theta = math.sin(angle)

        # Translate point to origin
        dx = self.x - center.x
        dy = self.y - center.y

        # Rotate around origin
        self.x = cos_theta * dx - sin_theta * dy + center.x
        self.y = sin_theta * dx + cos_theta * dy + center.y

    def get_length_to(self, p2: "Point") -> float:
        return math.sqrt(math.pow(self.x - p2.x, 2) + math.pow(self.y - p2.y, 2))

    def get_angle(self, p2: "Point") -> float:
        """Get the angle the given point is from the calling point"""
        return math.atan2(p2.y - self.y, p2.x - self.x)

    @staticmethod
    def cross(a: "Point", b: "Point") -> float:
        """2D cross product (returns scalar)"""
        return a.x * b.y - a.y * b.x

    def is_on_same_side(self, p: "Point", a: "Point", b: "Point") -> bool:
        """
        Check if self and P1 are on the same side of line AB
        """
        ab = b - a
        ap1 = p - a
        ap2 = self - a
        cross1 = Point.cross(ab, ap1)
        cross2 = Point.cross(ab, ap2)
        return cross1 * cross2 >= 0
