from enum import Enum


class EdgeMatchingAlgorithm(Enum):
    """Enum containing the available Algorithms"""

    MOCK = "MOCK"
    NEAREST_NEIGHBOR = "NEAREST_NEIGHBOR"
    BITMAP = "BITMAP"
    BITMAP_IMAGE = "BITMAP_IMAGE"
    HAUSDORFF = "HAUSDORFF"
    FRECHET = "FRECHET"
    EDGEDISTANCE = "EDGEDISTANCE"
