import random
from puzzle_solver.model.edge import Edge
from puzzle_solver.model.point import Point

LINEAR_SAMPLE_POINTS = 5
QUBIC_SAMPLE_POINTS = 15


def generate_edge_between(p1: Point, p2: Point, edge_id: str, inverted: bool = False) -> Edge:
    """
    inverted : boolean
        determines in what direction the tap will point
    """
    length_between = p1.get_length_to(p2)
    angle = p1.get_angle(p2)
    edge = generate_edge(length_between, edge_id)
    if inverted:
        edge.invert_y()

    edge.transform_to(p1)
    edge.rotate_points(p1, angle)
    return edge


def generate_straight_edge_between(p1: Point, p2: Point, edge_id: str) -> Edge:
    sample_points = 4 * LINEAR_SAMPLE_POINTS + 3 * QUBIC_SAMPLE_POINTS
    return Edge(sample_linear(p1, p2, sample_points), edge_id, piece_id=edge_id.split("_")[0])


def generate_edge(length: float, edge_id: str) -> Edge:
    center = get_random_center(length)
    tab_center_h = center  # todo + get_random_offset(length)*.5
    tab_width_top = get_tab_width_top(length)
    tab_width_bottom = tab_width_top * (0.4 + random.random() / 4)

    tab_height_avg = length * 0.15
    tab_height = tab_height_avg + (random.random() - 0.5) * tab_height_avg * 0.1
    tab_center_v = tab_height - (0.2 + random.random() * 0.2 * tab_height)

    p1 = Point(0, 0)
    p2 = Point(center - tab_width_bottom / 2 - length * 0.1, 0)
    p3 = Point(center - tab_width_bottom / 2, tab_center_v)
    p4 = Point(tab_center_h - tab_width_top / 2, tab_height)
    p5 = Point(tab_center_h + tab_width_top / 2, tab_height)
    p6 = Point(center + tab_width_bottom / 2, tab_center_v)
    p7 = Point(center + tab_width_bottom / 2 + length * 0.1, 0)
    p8 = Point(length, 0)

    diff_p34 = point_diff(p3, p4)
    diff_p56 = point_diff(p5, p6)

    c2 = Point(p3.x, 0)
    c3 = Point(p3.x + diff_p34.x, p3.y - diff_p34.y)
    c4 = Point(p4.x - 2 * diff_p34.x, p4.y + 2 * diff_p34.y)
    c5 = Point(p5.x + 2 * diff_p34.x, p5.y + 2 * diff_p34.y)
    c6 = Point(p6.x - diff_p56.x, p6.y - diff_p56.y)
    c7 = Point(p6.x, 0)

    edge_points: list[Point] = []
    edge_points += sample_linear(p1, p2, LINEAR_SAMPLE_POINTS)
    edge_points += sample_qubic(p2, c2, p3, c3, QUBIC_SAMPLE_POINTS)
    edge_points += sample_linear(p3, p4, LINEAR_SAMPLE_POINTS)
    edge_points += sample_qubic(p4, c4, p5, c5, QUBIC_SAMPLE_POINTS)
    edge_points += sample_linear(p5, p6, LINEAR_SAMPLE_POINTS)
    edge_points += sample_qubic(p6, c6, p7, c7, QUBIC_SAMPLE_POINTS)
    edge_points += sample_linear(p7, p8, LINEAR_SAMPLE_POINTS)
    # draw_points(edge_points)
    return Edge(edge_points, edge_id, piece_id=edge_id.split("_")[0])


def get_random_offset(length: float) -> float:
    return random.random() * 0.2 * length


def get_random_center(length: float) -> float:
    return length / 2 + get_random_offset(length)


def get_tab_width_top(length: float) -> float:
    width = length * 0.15
    width += random.random() * 0.1 * length
    return width


def point_diff(p1: Point, p2: Point) -> Point:
    return Point(abs(p1.x - p2.x), abs(p1.y - p2.y))


def sample_qubic(p1: Point, c1: Point, p2: Point, c2: Point, count: int) -> list[Point]:
    return [cubic_bezier(i / (count - 1), p1, c1, p2, c2) for i in range(count)]


def sample_linear(p1: Point, p2: Point, count: int) -> list[Point]:
    return [
        Point(
            (1 - i / (count - 1)) * p1.x + (i / (count - 1)) * p2.x,
            (1 - i / (count - 1)) * p1.y + (i / (count - 1)) * p2.y,
        )
        for i in range(count)
    ]


def cubic_bezier(t: float, p1: Point, c1: Point, p2: Point, c2: Point) -> Point:
    """
    t : float
        number between 0 and 1
    p1 : Point(x,y)
        starting point
    c1 : Point(x,y)
        control point attacht to starting point
    p2 : Point(x,y)
        ending point
    c2 : Point(x,y)
        control point attacht to ending point
    """
    u = 1 - t
    u2 = u * u
    u3 = u2 * u
    t2 = t * t
    t3 = t2 * t

    x = (u3 * p1.x) + (3 * u2 * t * c1.x) + (3 * u * t2 * c2.x) + (t3 * p2.x)
    y = (u3 * p1.y) + (3 * u2 * t * c1.y) + (3 * u * t2 * c2.y) + (t3 * p2.y)
    return Point(x, y)
