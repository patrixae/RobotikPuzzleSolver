import pathlib
from collections import Counter
from typing import Dict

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
    def compare_edges(cls, anchor_edge: Edge, fixture_edge: Edge) -> float:
        overlapping_points = cls.find_overlap(anchor_edge.points, fixture_edge.points)
        score = len(overlapping_points) / len(anchor_edge.points) * 100
        return score

    @classmethod
    def main(cls):
        edges = BitmapEdgeMatching.images_as_edges()
        anchor_identifier = 0
        anchor_edge = edges[anchor_identifier]
        for fixture_identifier in edges.keys():
            if anchor_identifier == fixture_identifier:
                continue
            fixture_edge = edges[fixture_identifier]
            score = BitmapEdgeMatching.compare_edges(anchor_edge=anchor_edge, fixture_edge=fixture_edge)
            print(score)


if __name__ == '__main__':
    BitmapEdgeMatching.main()
