import pathlib
from collections import Counter
from typing import Dict, Tuple

import numpy as np
import pandas as pd
from PIL import Image

from datamodels.datamodels import Edge, Point


class BitmapEdgeMatching:
    @classmethod
    def load_image_files(cls):
        tryout_file_path = pathlib.Path('../../resources/bitmap_tryouts/')  # Todo: Prettify filepath.
        filenames = [tryout_file_path / f.name for f in tryout_file_path.iterdir() if f.is_file()]
        return filenames

    @classmethod
    def images_as_edges(cls) -> Dict[int, Edge]:
        edges: Dict[int, Edge] = {}
        for identifier, file_path in enumerate(cls.load_image_files()):
            image = Image.open(file_path, "r")
            edge = cls.image_to_edge(image=image)
            edges[identifier] = edge
        return edges

    @classmethod
    def find_overlap(cls, anchor_points, fixture_points):
        # Todo: Could most definitely be solved better.
        fused_points = list(anchor_points.values()) + list(fixture_points.values())
        counter = Counter(fused_points)
        return [point for point, count in counter.items() if count > 1]

    @classmethod
    def image_to_edge(cls, image: Image):
        width, height = image.size
        points = {}
        count = 0
        for y in range(height):  # Each pixel has coordinates
            for x in range(width):
                SRGB = image.getpixel((x, y))
                S, R, G, B = SRGB  # Extract RGB values
                if B == 255:
                    points[count] = Point(y=y, x=x, r=0, g=0, b=0)
                    count += 1
        return Edge(points=points, amount_points=count, label="Top")

    @classmethod
    def compare_edges(cls, anchor_edge: Edge, fixture_edge: Edge) -> Tuple[float, float]:
        overlapping_points = cls.find_overlap(anchor_edge.points, fixture_edge.points)
        # Score-unidirectional: edges can have different amount of pixels. If one edge has 5 pixels and the other one has 3,
        # the 3 pixel edge can be mapped to 3 of the 5 pixels in the other edge, scoring 100%.
        # The 5 pixel edge can only match 3 pixels in the 3 pixel edge, therefore the score can only be 3/5*1ß0.
        score = len(overlapping_points) / len(anchor_edge.points) * 100
        # Score-bidirectional: possibility of edge matching should be the same for two edges, regardless which is anchor_edge and which is fixture_edge
        score_bidirectional = (len(overlapping_points) * 2) / (len(anchor_edge.points) + len(fixture_edge.points)) * 100
        return score, score_bidirectional

    @classmethod
    def main(cls):
        edges = BitmapEdgeMatching.images_as_edges()
        amount_edges = len(edges)

        row_names = list(edges.keys())
        col_names = list(edges.keys())

        score_matrix = np.zeros((amount_edges, amount_edges), dtype=np.float32)
        score_matrix_bi = np.zeros((amount_edges, amount_edges), dtype=np.float32)
        df = pd.DataFrame(score_matrix, index=row_names, columns=col_names)
        df_biscore = pd.DataFrame(score_matrix_bi, index=row_names, columns=col_names)

        for anchor_identifier in edges.keys():
            anchor_edge = edges[anchor_identifier]
            for fixture_identifier in edges.keys():
                if anchor_identifier == fixture_identifier:
                    df.loc[anchor_identifier, fixture_identifier] = None
                    df_biscore.loc[anchor_identifier, fixture_identifier] = None
                    continue
                fixture_edge = edges[fixture_identifier]
                score, score_bidirectional = BitmapEdgeMatching.compare_edges(anchor_edge=anchor_edge,
                                                                              fixture_edge=fixture_edge)
                df.loc[anchor_identifier, fixture_identifier] = score
                df_biscore.loc[anchor_identifier, fixture_identifier] = score_bidirectional


if __name__ == '__main__':
    BitmapEdgeMatching.main()
