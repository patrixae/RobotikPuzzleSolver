import cv2
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge
from puzzle_solver.model import Point


class BitmapEdgeMatcher(EdgeMatcher):
    @classmethod
    def match(cls, edge1: Edge, edge2: Edge):
        cls.match_masks(edge1=edge1, edge2=edge2)

    @staticmethod
    def calculate_similarity_score(mask1, mask2, xor_mask):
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

    @classmethod
    def match_masks(cls, edge1: Edge, edge2: Edge):
        """
        Computes the similarity score between two edges by comparing their binary masks.
        Converts both edges to binary masks, performs a bitwise XOR to visualize differences,
        and calculates a similarity score based on the XOR result.
        :param edge1: The first edge to compare.
        :param edge2: The second edge to compare.
        :return:
        """
        rotated_points = [Point(-p.x, -p.y) for p in edge2.get_points()]
        rotated_edge2 = Edge(rotated_points, id_=f"{edge2.id}_rotated")
        mask1 = cls.edge_to_mask(edge1)
        mask2 = cls.edge_to_mask(rotated_edge2)
        xor_mask = cv2.bitwise_xor(mask1, mask2)
        plt.figure(figsize=(4, 4))
        plt.imshow(xor_mask, cmap='gray', interpolation='nearest')
        plt.axis('off')
        plt.close()
        similarity_score = cls.calculate_similarity_score(mask1, mask2, xor_mask)
        return similarity_score

    @staticmethod
    def edge_to_mask(edge):
        """
        Converts an edge's coordinates into a black and white binary mask image.
        Draws the edge of the puzzle piece as a filled polygon on a matplotlib canvas, renders it to a pixel buffer
        and converts the result into a black and white image suitable for mask comparison.
        :param edge: The edge to be converted into a black and white binary mask image.
        :return:
        """
        points = edge.get_edge_coordinates()
        xs, ys = zip(*points)
        # Closes the Polygon
        if (xs[0], ys[0]) != (xs[-1], ys[-1]):
            xs = list(xs) + [xs[0]]
            ys = list(ys) + [ys[0]]

        fig, ax = plt.subplots()
        ax.fill(xs, ys, color='black')
        ax.axis('off')
        ax.fill(xs, ys, color='black')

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
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        _, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY_INV)

        return mask

    def straight_edge(self) -> Edge:
        raise NotImplementedError
