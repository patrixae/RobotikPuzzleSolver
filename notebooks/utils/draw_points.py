import matplotlib.pyplot as plt
from puzzle_solver.model import Point
from typing import Protocol, Union

class Drawable(Protocol):
    def get_points(self) -> list[Point]:
        ...

def draw_points(drawable: Union[Drawable, list[Drawable]]):
    drawables = drawable if isinstance(drawable, list) else [drawable]
    
    points: list[Point] = []
    for d in drawables:
        points += d.get_points()

    points_x = [point.x for point in points]
    points_y = [point.y for point in points]
    plt.scatter(points_x, points_y)