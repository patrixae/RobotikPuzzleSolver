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

    def straight_edge(self) -> Edge:
        raise NotImplementedError


if __name__ == "__main__":
    path_to_puzzle_json_other = f"{Path(__file__).parent}/../../../sample_data/puzzle_104/data.json"
    parsed_puzzle = get_parsed_puzzle(path_to_puzzle_json_other)
    all_edges = parsed_puzzle.get_edges()
    origins = ["piece_0101_edge_bottom",
              "piece_0104_edge_right",
              "piece_0105_edge_right",
              "piece_0105_edge_left",
              "piece_0106_edge_right",
              "piece_0107_edge_right",
              "piece_0108_edge_left",
              "piece_0109_edge_right",
              "piece_0109_edge_left",
              "piece_0110_edge_right",
              "piece_0111_edge_left",
              "piece_0112_edge_right",
              "piece_0113_edge_left",
              "piece_0201_edge_top",
              "piece_0201_edge_right",
              "piece_0201_edge_bottom",
              "piece_0202_edge_left",
              "piece_0204_edge_right",
              "piece_0204_edge_bottom",
              "piece_0205_edge_right",
              "piece_0205_edge_left",
              "piece_0206_edge_left",
              "piece_0210_edge_bottom",
              "piece_0210_edge_left",
              "piece_0301_edge_top",
              "piece_0302_edge_right",
              "piece_0302_edge_left",
              "piece_0303_edge_right",
              "piece_0303_edge_bottom",
              "piece_0303_edge_left",
              "piece_0304_edge_top",
              "piece_0304_edge_right",
              "piece_0305_edge_top",
              "piece_0305_edge_bottom",
              "piece_0305_edge_left",
              "piece_0306_edge_right",
              "piece_0308_edge_right",
              "piece_0308_edge_left",
              "piece_0309_edge_left",
              "piece_0310_edge_top",
              "piece_0310_edge_left",
              "piece_0311_edge_right",
              "piece_0312_edge_right",
              "piece_0312_edge_left",
              "piece_0313_edge_left",
              "piece_0401_edge_right",
              "piece_0401_edge_bottom",
              "piece_0402_edge_left",
              "piece_0403_edge_top",
              "piece_0403_edge_right",
              "piece_0404_edge_right",
              "piece_0404_edge_left",
              "piece_0405_edge_top",
              "piece_0405_edge_left",
              "piece_0406_edge_right",
              "piece_0407_edge_left",
              "piece_0408_edge_right",
              "piece_0409_edge_left",
              "piece_0412_edge_top",
              "piece_0412_edge_right",
              "piece_0501_edge_top",
              "piece_0502_edge_right",
              "piece_0502_edge_left",
              "piece_0503_edge_left",
              "piece_0504_edge_bottom",
              "piece_0506_edge_right",
              "piece_0506_edge_left",
              "piece_0507_edge_right",
              "piece_0507_edge_left",
              "piece_0508_edge_left",
              "piece_0510_edge_right",
              "piece_0511_edge_left",
              "piece_0512_edge_left",
              "piece_0513_edge_top",
              "piece_0513_edge_left",
              "piece_0602_edge_right",
              "piece_0603_edge_left",
              "piece_0604_edge_top",
              "piece_0604_edge_right",
              "piece_0605_edge_right",
              "piece_0606_edge_left",
              "piece_0607_edge_bottom",
              "piece_0609_edge_top",
              "piece_0609_edge_left",
              "piece_0610_edge_top",
              "piece_0611_edge_right",
              "piece_0612_edge_left",
              "piece_0613_edge_bottom",
              "piece_0702_edge_right",
              "piece_0703_edge_right",
              "piece_0703_edge_left",
              "piece_0704_edge_right",
              "piece_0704_edge_left",
              "piece_0705_edge_left",
              "piece_0706_edge_left",
              "piece_0707_edge_left",
              "piece_0708_edge_bottom",
              "piece_0709_edge_right",
              "piece_0709_edge_bottom",
              "piece_0710_edge_right",
              "piece_0710_edge_left",
              "piece_0712_edge_top",
              "piece_0712_edge_right",
              "piece_0712_edge_bottom",
              "piece_0713_edge_top",
              "piece_0713_edge_bottom",
              "piece_0713_edge_left",
              "piece_0802_edge_right",
              "piece_0802_edge_left",
              "piece_0803_edge_right",
              "piece_0804_edge_right",
              "piece_0805_edge_right",
              "piece_0806_edge_right",
              "piece_0806_edge_left",
              "piece_0807_edge_right",
              "piece_0807_edge_left",
              "piece_0808_edge_left",
              "piece_0809_edge_top",
              "piece_0811_edge_top",
              "piece_0812_edge_top",
              "piece_0812_edge_right",
              "piece_0813_edge_top",
              "piece_0813_edge_left",]
    top_edges = [i.strip() for i in ["	 piece_0201_edge_top    ",
                                              " piece_0105_edge_left       ",
                                              " piece_0106_edge_left       ",
                                              " piece_0104_edge_right      ",
                                              " piece_0107_edge_left       ",
                                              " piece_0108_edge_left       ",
                                              " piece_0107_edge_right      ",
                                              " piece_0110_edge_left       ",
                                              " piece_0108_edge_right      ",
                                              " piece_0111_edge_left       ",
                                              " piece_0110_edge_right      ",
                                              " piece_0113_edge_left       ",
                                              " piece_0112_edge_right      ",
                                              " piece_0101_edge_bottom     ",
                                              " piece_0202_edge_left       ",
                                              "	 piece_0301_edge_top    ",
                                              " piece_0201_edge_right      ",
                                              " piece_0205_edge_left       ",
                                              "	 piece_0304_edge_top    ",
                                              " piece_0206_edge_left       ",
                                              " piece_0204_edge_right      ",
                                              " piece_0205_edge_right      ",
                                              "	 piece_0310_edge_top    ",
                                              " piece_0209_edge_right      ",
                                              " piece_0201_edge_bottom     ",
                                              " piece_0303_edge_left       ",
                                              " piece_0301_edge_right      ",
                                              " piece_0304_edge_left       ",
                                              "	 piece_0403_edge_top    ",
                                              " piece_0302_edge_right      ",
                                              " piece_0204_edge_bottom     ",
                                              " piece_0305_edge_left       ",
                                              " piece_0205_edge_bottom     ",
                                              "	 piece_0405_edge_top    ",
                                              " piece_0304_edge_right      ",
                                              " piece_0307_edge_left       ",
                                              " piece_0309_edge_left       ",
                                              " piece_0307_edge_right      ",
                                              " piece_0308_edge_right      ",
                                              " piece_0210_edge_bottom     ",
                                              " piece_0309_edge_right      ",
                                              " piece_0312_edge_left       ",
                                              " piece_0313_edge_left       ",
                                              " piece_0311_edge_right      ",
                                              " piece_0312_edge_right      ",
                                              " piece_0402_edge_left       ",
                                              "	 piece_0501_edge_top    ",
                                              " piece_0401_edge_right      ",
                                              " piece_0303_edge_bottom     ",
                                              " piece_0404_edge_left       ",
                                              " piece_0405_edge_left       ",
                                              " piece_0403_edge_right      ",
                                              " piece_0305_edge_bottom     ",
                                              " piece_0404_edge_right      ",
                                              " piece_0407_edge_left       ",
                                              " piece_0406_edge_right      ",
                                              " piece_0409_edge_left       ",
                                              " piece_0408_edge_right      ",
                                              " piece_0312_edge_bottom     ",
                                              " piece_0413_edge_left       ",
                                              " piece_0401_edge_bottom     ",
                                              " piece_0503_edge_left       ",
                                              " piece_0501_edge_right      ",
                                              " piece_0502_edge_right      ",
                                              "	 piece_0604_edge_top    ",
                                              " piece_0507_edge_left       ",
                                              " piece_0505_edge_right      ",
                                              " piece_0508_edge_left       ",
                                              " piece_0506_edge_right      ",
                                              " piece_0507_edge_right      ",
                                              " piece_0511_edge_left       ",
                                              " piece_0510_edge_right      ",
                                              " piece_0511_edge_right      ",
                                              " piece_0413_edge_bottom     ",
                                              " piece_0512_edge_right      ",
                                              " piece_0603_edge_left       ",
                                              " piece_0602_edge_right      ",
                                              " piece_0504_edge_bottom     ",
                                              " piece_0605_edge_left       ",
                                              " piece_0606_edge_left       ",
                                              " piece_0605_edge_right      ",
                                              "	 piece_0707_edge_top    ",
                                              " piece_0509_edge_bottom     ",
                                              " piece_0608_edge_right      ",
                                              " piece_0510_edge_bottom     ",
                                              " piece_0612_edge_left       ",
                                              " piece_0611_edge_right      ",
                                              "	 piece_0713_edge_top    ",
                                              " piece_0703_edge_left       ",
                                              " piece_0704_edge_left       ",
                                              " piece_0702_edge_right      ",
                                              " piece_0705_edge_left       ",
                                              " piece_0703_edge_right      ",
                                              " piece_0704_edge_right      ",
                                              " piece_0705_edge_right      ",
                                              " piece_0706_edge_right      ",
                                              "	 piece_0808_edge_top    ",
                                              " piece_0710_edge_left       ",
                                              "	 piece_0809_edge_top    ",
                                              " piece_0711_edge_left       ",
                                              " piece_0709_edge_right      ",
                                              " piece_0612_edge_bottom     ",
                                              " piece_0713_edge_left       ",
                                              "	 piece_0812_edge_top    ",
                                              " piece_0613_edge_bottom     ",
                                              "	 piece_0813_edge_top    ",
                                              " piece_0712_edge_right      ",
                                              " piece_0803_edge_left       ",
                                              " piece_0801_edge_right      ",
                                              " piece_0804_edge_left       ",
                                              " piece_0805_edge_left       ",
                                              " piece_0806_edge_left       ",
                                              " piece_0807_edge_left       ",
                                              " piece_0805_edge_right      ",
                                              " piece_0808_edge_left       ",
                                              " piece_0806_edge_right      ",
                                              " piece_0807_edge_right      ",
                                              " piece_0709_edge_bottom     ",
                                              " piece_0711_edge_bottom     ",
                                              " piece_0712_edge_bottom     ",
                                              " piece_0813_edge_left       ",
                                              " piece_0713_edge_bottom     ",
                                              " piece_0812_edge_right      ", ]]
    matcher = BitmapEdgeMatcher(parsed_puzzle)
    for origin, best_fit in zip(origins,top_edges):
        print(origin, best_fit)
        origin_edge = [i for i in all_edges if i.id == origin][0]
        best_edge = [i for i in  all_edges if i.id == best_fit][0]
        matcher.match(origin_edge, best_edge)
