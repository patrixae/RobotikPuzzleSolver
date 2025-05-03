from typing import Tuple, List
from numpy.typing import NDArray  # type: ignore
import cv2
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas

# pylint: disable=R0401
from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge


class BitmapEdgeMatcher(EdgeMatcher):

    def match(self, edge1: Edge, edge2: Edge) -> float:
        return self.match_masks(edge1=edge1, edge2=edge2)

    @staticmethod
    def calculate_similarity_score(
        mask1: NDArray[np.uint8], mask2: NDArray[np.uint8], xor_mask: NDArray[np.uint8]
    ) -> float:
        """
        Compute the Intersection-over-Union (IoU) between two binary masks.
        Returns the Intersection over Union as in a range from 0 to 1.
        """
        diff_pixels = np.count_nonzero(xor_mask)
        area1 = np.count_nonzero(mask1)
        area2 = np.count_nonzero(mask2)
        intersection = (area1 + area2 - diff_pixels) / 2
        union = area1 + area2 - intersection
        return intersection / union

    def match_masks(self, edge1: Edge, edge2: Edge) -> float:
        """
        Computes the similarity score between two edges by comparing their binary masks.
        Converts both edges to binary masks, performs a bitwise XOR to visualize differences,
        and calculates a similarity score based on the XOR result.
        :param edge1: The first edge to compare.
        :param edge2: The second edge to compare.
        :return:
        """
        edge1.normalize()
        edge2.normalize()
        mask1: NDArray[np.uint8] = self.edge_to_mask(edge1)
        mask2: NDArray[np.uint8] = self.edge_to_mask(edge2)
        xor_mask: NDArray[np.uint8] = cv2.bitwise_xor(  # pylint: disable=no-member
            mask1, mask2
        ).astype(np.uint8)
        plt.figure(figsize=(4, 4))
        plt.imshow(xor_mask, cmap="gray", interpolation="nearest")
        plt.axis("off")
        plt.close()
        similarity_score = self.calculate_similarity_score(mask1, mask2, xor_mask)
        return similarity_score

    @staticmethod
    def edge_to_mask(edge: Edge) -> NDArray[np.uint8]:
        """
        Converts an edge's coordinates into a black and white binary mask image.
        Draws the edge of the puzzle piece as a filled polygon on a matplotlib canvas,
        renders it to a pixel buffer and converts the result into a black and
        white image suitable for mask comparison.
        :param edge: The edge to be converted into a black and white binary mask image.
        :return:
        """
        points: List[Tuple[float, float]] = edge.get_edge_coordinates()
        xs, ys = zip(*points)
        # Closes the Polygon
        if (xs[0], ys[0]) != (xs[-1], ys[-1]):
            xs = tuple(xs) + (xs[0],)
            ys = tuple(ys) + (ys[0],)

        fig, ax = plt.subplots()
        ax.fill(xs, ys, color="black")
        ax.axis("off")
        ax.fill(xs, ys, color="black")

        # Render canvas
        canvas = FigureCanvas(fig)
        canvas.draw()
        w, h = canvas.get_width_height()
        buf_argb = canvas.tostring_argb()
        plt.close(fig)

        # Convert to numpy array
        arr = np.frombuffer(buf_argb, dtype=np.uint8).reshape(h, w, 4)
        rgb = arr[..., [1, 2, 3]]
        # Convert to grayscale and binary mask
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)  # pylint: disable=no-member
        _, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY_INV)  # pylint: disable=no-member
        return mask.astype(np.uint8, copy=False)

    def straight_edge(self) -> Edge:
        raise NotImplementedError

    def straight_edge(self) -> Edge:
        raise NotImplementedError


if __name__ == "__main__":
    from puzzle_solver.test_data import get_puzzle

    puzzle = get_puzzle(rows=5, cols=5)
    puzzle.normalize()
    """
    #Todo: Is there a problem regarding duplicated edge ids?
    from collections import Counter
    edge_ids = [edge.id for edge in puzzle.get_edges()]
    counter = Counter(edge_ids)
    duplicates = [point for point, count in counter.items() if count > 1]
    """
    edge_matcher = BitmapEdgeMatcher(puzzle=puzzle)
