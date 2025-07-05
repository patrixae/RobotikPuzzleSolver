# pylint: disable=no-member

from typing import List, Tuple

import cv2
import numpy as np
from numpy.typing import NDArray  # type: ignore

from puzzle_solver.edge_matcher.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge, Puzzle, EdgeType

import matplotlib.pyplot as plt

class ImageBitmapEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle = puzzle
        self.max_height, self.max_length = self.puzzle.get_max_edge_height_and_length()
        self.max_height *= 2

    def match(self, edge1: Edge, edge2: Edge) -> float:
        """
        Compares two edges and returns a similarity score between 0.0 (no match)
        and 1.0 (perfect match).
        """
        #edge1.normalize()
        #edge2.normalize()
        if (
            (edge1.type == edge2.type)
            or (edge1.type == EdgeType.OUTER)
            or (edge2.type == EdgeType.OUTER)
            or (edge1.piece_id == edge2.piece_id)
        ):
            score = 0.0
            return score

        # Step 1: Create binary masks
        # if edge1.edge_window is None:
        #     mask1: NDArray[np.uint8] = self.to_binary_mask(edge1)
        #     edge1.edge_window = self.extract_edge_window_from_mask(
        #         mask1, edge1, self.max_height, self.max_length
        #     )
        # if edge2.edge_window is None:
        #     mask2: NDArray[np.uint8] = self.to_binary_mask(edge2)
        #     edge2.edge_window = self.extract_edge_window_from_mask(
        #         mask2, edge2, self.max_height, self.max_length
        #     )
        mask1: NDArray[np.uint8] = self.to_binary_mask(edge1)
        edge1.edge_window = self.extract_edge_window_from_mask(
                mask1, edge1, self.max_height, self.max_length
            )
        mask2: NDArray[np.uint8] = self.to_binary_mask(edge2)
        edge2.edge_window = self.extract_edge_window_from_mask(
            mask2, edge2, self.max_height, self.max_length
        )
        cv2.imwrite(f"mask_{edge1.piece_id}.png", mask1)
        cv2.imwrite(f"mask_{edge2.piece_id}.png", mask2)
        cv2.imwrite(f"window_{edge1.piece_id}.png", edge1.edge_window)
        cv2.imwrite(f"window_{edge2.piece_id}.png", edge2.edge_window)

        # Step 3: Rotate edge 2 by 180°
        rot_center = (
            edge2.edge_window.shape[1] // 2,
            edge2.edge_window.shape[0] // 2,
        )
        rotation_matrix = cv2.getRotationMatrix2D(rot_center, 180, 1.0)
        rotated_mask2 = cv2.warpAffine(
            edge2.edge_window,
            rotation_matrix,
            (edge2.edge_window.shape[1], edge2.edge_window.shape[0]),
            flags=cv2.INTER_NEAREST,
            borderValue=(0, 0, 0),
        )
        cv2.imwrite(f"rotated_mask2_{edge2.piece_id}.png", rotated_mask2)

        # Step 4: XOR comparison
        xor_result = cv2.bitwise_xor(edge1.edge_window, rotated_mask2)
        cv2.imwrite(f"xor_{edge1.piece_id}_{edge2.piece_id}.png", xor_result)

        # Step 5: Calculate score from a cropped center window
        cropped_xor_result = self.crop_center_window(xor_result, edge1, edge2)  # type: ignore
        cv2.imwrite(f"cropped_xor_{edge1.piece_id}_{edge2.piece_id}.png", cropped_xor_result)

        total_pixels = cropped_xor_result.size
        mismatched_pixels = np.count_nonzero(cropped_xor_result)
        score = mismatched_pixels / total_pixels
        return score

    def to_binary_mask(self, edge: Edge) -> NDArray[np.uint8]:
        """
        Creates a binary mask from the puzzle piece image corresponding to the given edge.
        """
        if edge.piece_id is None:
            raise ValueError("Edge is not associated with a PuzzlePiece.")
        # Temporary debugging fix for image path
        piece = [piece for piece in self.puzzle if piece.id == edge.piece_id][0]

        img = [piece for piece in self.puzzle if piece.id == edge.piece_id][0].image_data
        if img is None:
            raise ValueError("Puzzle piece doesn't have image data.")
        # if img.shape[2] == 4:
        # extract transparent mask
        #    alpha = img[:, :, 3]
        # non transparent parts are white
        #    mask = np.where(alpha > 0, 255, 0).astype(np.uint8)
        # else:
        # if no alpha channel is available, the threshold determines the background
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 41, 255, cv2.THRESH_BINARY)  # type: ignore

        return mask

    @staticmethod
    def extract_edge_window_from_mask(
        mask: NDArray[np.uint8],
        edge: Edge,
        window_height: float,
        window_length: float,
    ) -> NDArray[np.uint8]:  # Rückgabe auch uint8
        """
        Extracts a rectangular window from the binary mask image, aligned with the given edge.
        """
        if not edge.hough_vertices:
            raise ValueError("There are no Hough Vertices set")
        p1, p2 = edge.hough_vertices

        pt1 = np.array([p1.x, p1.y], dtype=np.float32)
        pt2 = np.array([p2.x, p2.y], dtype=np.float32)
        edge_vector = pt2 - pt1
        edge_length = edge.get_edge_length()

        direction_unit = edge_vector / edge_length
        normal_unit = np.array([-direction_unit[1], direction_unit[0]], dtype=np.float32)

        # Center of the edge
        center = (pt1 + pt2) / 2

        # Define the start and end point of the window centered on the edge
        pt_start = center - direction_unit * (window_length / 2)
        pt_end = center + direction_unit * (window_length / 2)

        output_size = (int(window_length), int(window_height))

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
                pt_start - normal_unit * (window_height / 2),
                pt_end - normal_unit * (window_height / 2),
                pt_end + normal_unit * (window_height / 2),
                pt_start + normal_unit * (window_height / 2),
            ],
            dtype=np.float32,
        )

        m = cv2.getPerspectiveTransform(src_quad, dst_quad)
        warped = cv2.warpPerspective(mask, m, output_size, flags=cv2.INTER_NEAREST)
        # Nach dem warpen:
        if warped.ndim == 2 or (warped.ndim == 3 and warped.shape[2] == 1):
            warped_bgr = cv2.cvtColor(warped, cv2.COLOR_GRAY2BGR)
        else:
            warped_bgr = warped.copy()  # Ist schon BGR

        h, w = warped_bgr.shape[:2]
        center_x = w // 2
        center_y = h // 2

        cv2.line(warped_bgr, (0, center_y), (w - 1, center_y), (0, 0, 255), 2)  # horizontal
        cv2.line(warped_bgr, (center_x, 0), (center_x, h - 1), (0, 0, 255), 2)  # vertikal

        cv2.imwrite(f"window_farbe_{edge.piece_id}.png", warped_bgr)

        # Für Rückgabe:
        return warped

    @staticmethod
    def _horizontal_mirror(points: List[Tuple[float, float]], height: int) -> NDArray[np.int32]:
        return np.array([[x, height - y] for x, y in points], dtype=np.int32)

    @staticmethod
    def _vertical_mirror(points: List[Tuple[float, float]], width: int) -> NDArray[np.int32]:
        return np.array([[width - x, y] for x, y in points], dtype=np.int32)

    def get_convex_hull(
        self, edge1: Edge, edge2: Edge, image: NDArray[np.uint8], y_offset: int = 0
    ) -> NDArray[np.uint8]:
        """
        How does the Y-Offset work: The OpenCV Coordinate System starts with 0,0 in the
        top left corner. We therefore need to add the max height of the largest edge
        to the normalised contour coords so that it aligns with the middle of the result
        image (xor-height//2). In the x axis doesnt need to be adjusted as the length
        of the image should be as wide a the widest edge in the
        comparison.
        :param y_offset:
        :param image:
        :param edge1:
        :param edge2:
        :return:
        """

        padding = y_offset * 2 * 0.3
        points_edge1 = [(point.x, point.y + y_offset) for point in edge1.get_points()]
        offset_points_start_edge1 = [
            (edge1.get_points()[0].x, edge1.get_points()[0].y + y_offset + padding),
            (edge1.get_points()[0].x, edge1.get_points()[0].y + y_offset - padding),
            (edge1.get_points()[-1].x, edge1.get_points()[-1].y + y_offset + padding),
            (edge1.get_points()[-1].x, edge1.get_points()[-1].y + y_offset - padding),
        ]
        points_edge1 += offset_points_start_edge1
        points_edge2 = [(point.x, point.y + y_offset) for point in edge2.get_points()]
        offset_points_start_edge2 = [
            (edge2.get_points()[0].x, edge2.get_points()[0].y + y_offset + padding),
            (edge2.get_points()[0].x, edge2.get_points()[0].y + y_offset - padding),
            (edge2.get_points()[-1].x, edge2.get_points()[-1].y + y_offset + padding),
            (edge2.get_points()[-1].x, edge2.get_points()[-1].y + y_offset - padding),
        ]
        points_edge2 += offset_points_start_edge2
        if edge1.type == EdgeType.MALE:
            contour1 = self._horizontal_mirror(points_edge1, image.shape[0])
            contour2 = self._horizontal_mirror(points_edge2, image.shape[0])
        else:
            contour1 = np.array(points_edge1, dtype=np.int32)
            contour2 = self._vertical_mirror(points_edge2, image.shape[1])

        combined_contour = np.concatenate((contour1, contour2))
        hull = cv2.convexHull(combined_contour).astype(np.int32)
        mask = np.zeros(image.shape[:2], dtype=np.uint8)
        cv2.fillConvexPoly(mask, hull, color=(255,))
        result = image.copy()
        result[mask == 0] = 255  # make background white
        cv2.polylines(mask, [hull], isClosed=False, color=(255, 0), thickness=2)
        cv2.polylines(mask, [hull], isClosed=False, color=(0, 255), thickness=1)

        if result.ndim == 2 or (result.ndim == 3 and result.shape[2] == 1):
            result_vis = cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)
        else:
            result_vis = result.copy()

        # 1. Die Kontur der Kante einzeichnen (z.B. von edge1)
        #    (alle Punkte entlang der Kante, als geschlossene rote Linie)
        h = result_vis.shape[0]
        contour_points = np.array([(int(pt.x), int(h - (pt.y + y_offset))) for pt in edge1.get_points()],
                                  dtype=np.int32)
        cv2.polylines(result_vis, [contour_points], isClosed=False, color=(0, 0, 255), thickness=2)  # rot

        # 2. Die konvexe Hülle (Hull) einzeichnen
        cv2.polylines(result_vis, [hull], isClosed=True, color=(0, 0, 255), thickness=2)  # rot

        # 3. Bild abspeichern (z.B. mit den Edge-IDs als Namen)
        cv2.imwrite(f"hull_and_edge_{edge1.piece_id}_{edge2.piece_id}.png", result_vis)
        return result

    def crop_center_window(
        self,
        mask: NDArray[np.uint8],
        edge1: Edge,
        edge2: Edge,
    ) -> NDArray[np.uint8]:
        """
        Crops a central window from the given image to ignore border areas.
        """
        h = mask.shape[0]
        w = mask.shape[1]

        edge_length1 = edge1.get_edge_length()
        edge_length2 = edge2.get_edge_length()
        crop_w = int(max(edge_length1, edge_length2))
        edge1_h = int(edge1.get_edge_height(padding=0))
        edge2_h = int(edge2.get_edge_height(padding=0))
        max_height = max(edge1_h, edge2_h)

        middle_x = (w - crop_w) // 2
        middle_y = h // 2
        padding = max_height

        if edge1.type == EdgeType.MALE:
            cropped = mask[middle_y - max_height : middle_y + padding, middle_x : middle_x + crop_w]
        else:
            cropped = mask[middle_y - padding : middle_y + max_height, middle_x : middle_x + crop_w]

        convex_hulled = self.get_convex_hull(
            edge1=edge1, edge2=edge2, y_offset=max_height, image=cropped
        )

        return convex_hulled
