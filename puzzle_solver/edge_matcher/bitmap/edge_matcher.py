from pathlib import Path
from typing import Tuple, List

import cv2
import numpy as np
from numpy.typing import NDArray  # type: ignore

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge, Puzzle
from puzzle_solver.file_parser import get_puzzle as get_parsed_puzzle
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas

class BitmapEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle) -> None:
        self.puzzle: Puzzle = puzzle
        self.max_height, self.max_length = self.puzzle.get_max_edge_height_and_length()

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
        try:
            return intersection / union
        except ZeroDivisionError:
            print("ZeroDivisionError", intersection, union)
            return 0.0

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
        if not edge1.equidistant_edge:
            edge1.equidistant_edge = edge1.get_edge_with_point_count(600)
        edge2.normalize()

        if not edge2.equidistant_edge:
            edge2.equidistant_edge = edge2.get_edge_with_point_count(600)

        mask1: NDArray[np.uint8] = self.edge_to_mask(edge1.equidistant_edge)
        mask2: NDArray[np.uint8] = self.edge_to_mask(edge2.equidistant_edge)
        # cv2.imwrite(f"{edge1.id}_mask.png", mask1)
        # cv2.imwrite(f"{edge2.id}mask.png", mask2)
        xor_mask: NDArray[np.uint8] = cv2.bitwise_xor(  # pylint: disable=no-member
            mask1, mask2
        ).astype(np.uint8)
        #cv2.imwrite(f"./xor/XOR_{edge1.id}_{edge2.id}.png", xor_mask)
        similarity_score = self.calculate_similarity_score(mask1, mask2, xor_mask)
        return similarity_score

    def edge_to_mask(self, edge: Edge, image_size: int = 512) -> NDArray[np.uint8]:
        """
        Converts an edge's coordinates into a black and white binary mask image.
        Draws the edge of the puzzle piece as a filled polygon on a matplotlib canvas,
        renders it to a pixel buffer and converts the result into a black and
        white image suitable for mask comparison.
        :param edge: The edge to be converted into a black and white binary mask image.
        :return:
        """
        if edge.mask is not None:
            return edge.mask

        # Get and close edge points
        points: List[Tuple[float, float]] = edge.get_edge_coordinates()
        xs, ys = zip(*points)
        if (xs[0], ys[0]) != (xs[-1], ys[-1]):
            xs = xs + (xs[0],)
            ys = ys + (ys[0],)

        xs = np.array(xs)
        ys = np.array(ys)

        # Scale all shapes to fit within image_size, keeping consistent scale across all edges
        scale_x = image_size / self.max_length
        scale_y = image_size / self.max_height
        scale = min(scale_x, scale_y)

        # Offset all shapes to start at (0,0)
        xs = xs * scale
        ys = ys * scale

        fig = plt.figure(figsize=(image_size / 100, image_size / 100), dpi=100)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.fill(xs, ys, color='black')
        ax.set_xlim(0, image_size)
        ax.set_ylim(0, image_size)
        ax.axis('off')

        canvas = FigureCanvas(fig)
        canvas.draw()
        buf = np.asarray(canvas.buffer_rgba())[:, :, :3]
        buf = buf.reshape((image_size, image_size, 3))
        plt.close(fig)

        gray = cv2.cvtColor(buf, cv2.COLOR_RGB2GRAY)
        _, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY_INV)
        edge.mask = mask.astype(np.uint8, copy=False)
        return edge.mask
