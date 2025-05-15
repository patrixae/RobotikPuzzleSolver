import math
from math import gamma

import cv2
import numpy as np
from typing import Tuple

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge
from puzzle_solver.model import Point


class ImageBitmapEdgeMatcher(EdgeMatcher):
    def match(self, edge1: Edge, edge2: Edge) -> float:
        """
        Compares two edges and returns a similarity score between 0.0 (no match)
        and 1.0 (perfect match).
        """
        # Step 0: Incompatible edge types (e.g., both male or both female) cannot match
        # if edge1.type == EdgeType.OUTER or edge2.type == EdgeType.OUTER or \
        #         (edge1.type == EdgeType.MALE and edge2.type == EdgeType.MALE) or \
        #         (edge1.type == EdgeType.FEMALE and edge2.type == EdgeType.FEMALE):
        #     return 0.0

        # Step 1: Create binary masks
        mask1: np.ndarray = self.to_binary_mask(edge1)
        mask2: np.ndarray = self.to_binary_mask(edge2)

        # Step 2: Extract edge windows
        length1: float = edge1.get_edge_length()
        length2: float = edge2.get_edge_length()
        window_width: int = int(max(length1, length2))
        height1: float = self.determine_window_height(edge1)
        height2: float = self.determine_window_height(edge2)
        window_height: int = int(max(height1, height2)) + 50
        extracted_mask1: np.ndarray
        start1: Point
        end1: Point
        extracted_mask1, start1, end1 = self.extract_edge_window_from_mask(mask1, edge1,
                                                                           window_width,
                                                                           window_height)
        extracted_mask2: np.ndarray
        start2: Point
        end2: Point
        extracted_mask2, start2, end2 = self.extract_edge_window_from_mask(mask2, edge2,
                                                                           window_width,
                                                                           window_height)

        # Step 3: Rotate edge 2 by 180°
        rot_center: tuple[int, int] = (extracted_mask2.shape[1] // 2,
                                       extracted_mask2.shape[0] // 2)
        rotation_matrix: np.ndarray = cv2.getRotationMatrix2D(rot_center, 180, 1.0)
        rotated_mask2: np.ndarray = cv2.warpAffine(extracted_mask2, rotation_matrix,
                                                   (extracted_mask2.shape[1], extracted_mask2.shape[0]),
                                                   flags=cv2.INTER_NEAREST, borderValue=(0, 0, 0))

        # Step 4: XOR comparison
        xor_result: np.ndarray = cv2.bitwise_xor(extracted_mask1, rotated_mask2)

        # Step 5: Calculate score from a cropped center window
        cropped_xor_result: np.ndarray = self.crop_center_window(xor_result)
        total_pixels: int = cropped_xor_result.size
        mismatched_pixels: int = np.count_nonzero(cropped_xor_result)
        score: float = (mismatched_pixels / total_pixels) ** gamma(4)
        print(score)
        return score

    @staticmethod
    def to_binary_mask(edge: Edge) -> np.ndarray:
        """
        Creates a binary mask from the puzzle piece image corresponding to the given edge.
        Black background is removed, the puzzle piece remains.
        The mask has the same size as the original image.

        Args:
            edge (Edge): An edge of the puzzle piece

        Returns:
            np.ndarray: Binary mask (dtype=uint8, values: 0 = background,
            255 = puzzle piece)
        """

        image_path = edge.puzzle_piece.image_path
        # Todo: Only Debugging. Delete! Also, if this approach works, just read in the image while instantiating the Edge object and ditch this code.
        image_path = f"../sample_data/sample_01/images/{image_path.split("/")[-1]}"
        img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)

        gray: np.ndarray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 41, 255, cv2.THRESH_BINARY)
        mask: np.ndarray

        return mask

    @staticmethod
    def extract_edge_window_from_mask(mask: np.ndarray, edge: Edge, window_width: int, window_height: int) -> \
            Tuple[np.ndarray, Point, Point]:
        """
        Extracts a rectangular window from the binary mask image, aligned with the given edge.
        The window is oriented such that the edge lies horizontally in the center, and the
        surrounding area is included based on the specified width and height. A perspective
        transformation is used to straighten and normalize the region along the edge.

        Args:
            mask (np.ndarray): The binary mask of the puzzle piece image.
            edge (Edge): The edge along which the window will be extracted.
            window_width (int): The desired width of the output window (along the edge direction).
            window_height (int): The desired height of the output window (perpendicular to the edge).

        Returns:
            Tuple[np.ndarray, Point, Point]: A tuple containing:
                - The warped binary mask window (aligned with the edge),
                - The transformed start point of the edge within the window,
                - The transformed end point of the edge within the window.
        """
        p1: Point
        p2: Point
        p1, p2 = edge.get_edge_vertices()
        pt1: np.ndarray = np.array([p1.x, p1.y], dtype=np.float32)
        pt2: np.ndarray = np.array([p2.x, p2.y], dtype=np.float32)
        edge_vector: np.ndarray = pt2 - pt1
        edge_length: np.floating = np.linalg.norm(edge_vector)

        direction_unit: np.ndarray = edge_vector / edge_length
        normal_unit: np.ndarray = np.array([-direction_unit[1], direction_unit[0]])

        pt1_scaled: np.ndarray = pt1
        pt2_scaled: np.ndarray = pt1 + direction_unit * window_width

        output_size: tuple[int, int] = (int(window_width), int(window_height))

        dst_quad: np.ndarray = np.array([
            [0, 0],
            [output_size[0] - 1, 0],
            [output_size[0] - 1, output_size[1] - 1],
            [0, output_size[1] - 1]
        ], dtype=np.float32)

        src_quad: np.ndarray = np.array([
            pt1_scaled - normal_unit * (window_height // 2),
            pt2_scaled - normal_unit * (window_height // 2),
            pt2_scaled + normal_unit * (window_height // 2),
            pt1_scaled + normal_unit * (window_height // 2)
        ], dtype=np.float32)

        m: np.ndarray = cv2.getPerspectiveTransform(src_quad, dst_quad)

        warped: np.ndarray = cv2.warpPerspective(mask, m, output_size, flags=cv2.INTER_NEAREST)

        start_transformed: np.ndarray = cv2.perspectiveTransform(np.array([[pt1]], dtype=np.float32), m)[0][0]
        end_transformed: np.ndarray = cv2.perspectiveTransform(np.array([[pt2_scaled]], dtype=np.float32), m)[0][0]

        start_point: Point = Point(float(start_transformed[0]), float(start_transformed[1]))
        end_point: Point = Point(float(end_transformed[0]), float(end_transformed[1]))

        return warped, start_point, end_point

    @staticmethod
    def crop_center_window(mask: np.ndarray, width_ratio: float = 0.95, height_ratio: float = 1.0) -> np.ndarray:
        """
        Crops a central window from the given image to ignore border areas.
        The window size is determined relative to the original image dimensions.

        Args:
            mask (np.ndarray): The input image
            width_ratio (float): Fraction of the image width to include in the central window
            height_ratio (float): Fraction of the image height to include in the central window

        Returns:
            np.ndarray: The cropped central window.
        """
        h: int = mask.shape[0]
        w: int = mask.shape[1]

        crop_w: int = int(w * width_ratio)
        crop_h: int = int(h * height_ratio)

        start_x: int = (w - crop_w) // 2
        start_y: int = (h - crop_h) // 2

        cropped: np.ndarray = mask[start_y:start_y + crop_h, start_x:start_x + crop_w]

        return cropped

    @staticmethod
    def determine_window_height(edge: Edge) -> float:
        """
        Determines the required height of the window (in pixels) to capture the full curvature of the edge.
        The edge is aligned along its connecting axis to measure the maximum deviation in the y-direction.
        """

        # Copy points to avoid modifying the original data
        aligned_points: list[Point] = [Point(p.x, p.y) for p in edge.get_points()]

        start: Point = aligned_points[0]
        end: Point = aligned_points[-1]

        # Compute rotation angle
        dx: float = end.x - start.x
        dy: float = end.y - start.y
        angle: float = math.atan2(dy, dx)

        # Rotate points
        for p in aligned_points:
            p.rotate_point(start, -angle)

        y_values: list[float] = [abs(p.y - start.y) for p in aligned_points]
        max_y: float = max(y_values)

        # Add safety padding
        padding: int = 5

        return max_y * 2 + padding

    def straight_edge(self) -> Edge:
        raise NotImplementedError
