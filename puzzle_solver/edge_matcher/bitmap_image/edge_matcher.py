import math
from typing import Tuple
import numpy as np
from numpy.typing import NDArray  # type: ignore
import cv2

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.file_parser import get_sample_1, get_puzzle
from puzzle_solver.model import Edge, Point


class ImageBitmapEdgeMatcher(EdgeMatcher):
    def match(self, edge1: Edge, edge2: Edge) -> float:
        """
        Compares two edges and returns a similarity score between 0.0 (no match)
        and 1.0 (perfect match).
        """

        # Step 1: Create binary masks
        mask1: NDArray[np.uint8] = self.to_binary_mask(edge1)
        mask2: NDArray[np.uint8] = self.to_binary_mask(edge2)
        cv2.imwrite(f'{edge1.id}.png', mask1)
        cv2.imwrite(f'{edge2.id}.png', mask2)

        # Step 2: Extract edge windows
        length1: float = edge1.get_edge_length()
        length2: float = edge2.get_edge_length()
        window_width: int = int(max(length1, length2))
        height1: float = self.determine_window_height(edge1)
        height2: float = self.determine_window_height(edge2)
        window_height: int = int(max(height1, height2)) + 50

        extracted_mask1, _, _ = self.extract_edge_window_from_mask(
            mask1, edge1, window_width, window_height
        )
        extracted_mask2, _, _ = self.extract_edge_window_from_mask(
            mask2, edge2, window_width, window_height
        )
        cv2.imwrite(f'{edge1.id}_ext.png', extracted_mask1)
        cv2.imwrite(f'{edge2.id}_ext.png', extracted_mask2)
        # Step 3: Rotate edge 2 by 180°
        rot_center = (
            extracted_mask2.shape[1] // 2,
            extracted_mask2.shape[0] // 2,
        )
        rotation_matrix = cv2.getRotationMatrix2D(rot_center, 180, 1.0)  # pylint: disable=no-member
        rotated_mask2 = cv2.warpAffine(  # pylint: disable=no-member
            extracted_mask2,
            rotation_matrix,
            (extracted_mask2.shape[1], extracted_mask2.shape[0]),
            flags=cv2.INTER_NEAREST,  # pylint: disable=no-member
            borderValue=(0, 0, 0),
        )
        cv2.imwrite(f'{edge2.id}_rot.png', rotated_mask2)
        # Step 4: XOR comparison
        xor_result = cv2.bitwise_xor(extracted_mask1, rotated_mask2)  # pylint: disable=no-member
        cv2.imwrite(f'xor.png', xor_result)
        # Step 5: Calculate score from a cropped center window
        cropped_xor_result = self.crop_center_window(xor_result)  # type: ignore
        total_pixels = cropped_xor_result.size
        mismatched_pixels = np.count_nonzero(cropped_xor_result)
        score = (mismatched_pixels / total_pixels) ** math.gamma(4)
        print(score)
        return score

    @staticmethod
    def to_binary_mask(edge: Edge) -> NDArray[np.uint8]:
        """
        Creates a binary mask from the puzzle piece image corresponding to the given edge.
        """
        if edge.piece_id is None:
            raise ValueError("Edge is not associated with a PuzzlePiece.")
        # Temporary debugging fix for image path
        image_path = f"../../../sample_data/sample_01/images/{edge.piece_id}.png"
        img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)  # pylint: disable=no-member

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)  # pylint: disable=no-member
        _, mask = cv2.threshold(  # pylint: disable=no-member
            gray, 41, 255, cv2.THRESH_BINARY  # pylint: disable=no-member
        )

        return mask  # type: ignore

    @staticmethod
    def extract_edge_window_from_mask(
        mask: NDArray[np.uint8],  # input muss uint8 sein
        edge: Edge,
        window_width: int,
        window_height: int,
    ) -> Tuple[NDArray[np.uint8], Point, Point]:  # Rückgabe auch uint8
        """
        Extracts a rectangular window from the binary mask image, aligned with the given edge.
        """
        p1, p2 = edge.hough_vertices

        pt1 = np.array([p1.x, p1.y], dtype=np.float32)
        pt2 = np.array([p2.x, p2.y], dtype=np.float32)
        edge_vector = pt2 - pt1
        edge_length = float(np.linalg.norm(edge_vector))

        direction_unit = edge_vector / edge_length
        normal_unit = np.array([-direction_unit[1], direction_unit[0]], dtype=np.float32)

        pt1_scaled = pt1
        pt2_scaled = pt1 + direction_unit * window_width

        output_size = (int(window_width), int(window_height))

        dst_quad = np.array(
            [
                [0, 0],
                [output_size[0] - 1, 0],
                [output_size[0] - 1, output_size[1] - 1],
                [0, output_size[1] - 1],
            ],
            dtype=np.float32,
        )

        src_quad = np.array(
            [
                pt1_scaled - normal_unit * (window_height // 2),
                pt2_scaled - normal_unit * (window_height // 2),
                pt2_scaled + normal_unit * (window_height // 2),
                pt1_scaled + normal_unit * (window_height // 2),
            ],
            dtype=np.float32,
        )

        m = cv2.getPerspectiveTransform(src_quad, dst_quad)  # pylint: disable=no-member
        warped = cv2.warpPerspective(  # pylint: disable=no-member
            mask, m, output_size, flags=cv2.INTER_NEAREST  # pylint: disable=no-member
        )

        start_transformed_arr = np.array([[pt1]], dtype=np.float32)
        end_transformed_arr = np.array([[pt2_scaled]], dtype=np.float32)

        start_transformed = cv2.perspectiveTransform(  # pylint: disable=no-member
            start_transformed_arr, m
        )[0][0]
        end_transformed = cv2.perspectiveTransform(  # pylint: disable=no-member
            end_transformed_arr, m
        )[0][0]

        start_point = Point(float(start_transformed[0]), float(start_transformed[1]))
        end_point = Point(float(end_transformed[0]), float(end_transformed[1]))

        return warped, start_point, end_point  # type: ignore

    @staticmethod
    def crop_center_window(
        mask: NDArray[np.uint8],  # input ist uint8
        width_ratio: float = 0.95,
        height_ratio: float = 1.0,
    ) -> NDArray[np.uint8]:
        """
        Crops a central window from the given image to ignore border areas.
        """
        h = mask.shape[0]
        w = mask.shape[1]

        crop_w = int(w * width_ratio)
        crop_h = int(h * height_ratio)

        start_x = (w - crop_w) // 2
        start_y = (h - crop_h) // 2

        cropped = mask[start_y : start_y + crop_h, start_x : start_x + crop_w]
        return cropped

    @staticmethod
    def determine_window_height(edge: Edge) -> float:
        """
        Determines the required height of the window to capture the full curvature of the edge.
        """
        aligned_points = edge.get_points()
        start = aligned_points[0]
        end = aligned_points[-1]

        dx = end.x - start.x
        dy = end.y - start.y
        angle = math.atan2(dy, dx)

        for p in aligned_points:
            p.rotate_point(start, -angle)

        y_values = [abs(p.y - start.y) for p in aligned_points]
        max_y = max(abs(edge.get_points()[0].y - start.y))

        padding = 5
        return max_y * 2 + padding

if __name__ == '__main__':
    #puzzle = get_sample_1("../../../sample_data/sample_01/data.json")
    puzzle = get_puzzle("../../../sample_data/sample_01/puzzle-pieces-export.json")
    edge1 = puzzle.pieces[0].right_edge
    edge2 = puzzle.pieces[1].left_edge
    ImageBitmapEdgeMatcher().match(edge1, edge2)