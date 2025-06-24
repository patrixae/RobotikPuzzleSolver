# type: ignore
from typing import Any

import os
import time

import rclpy
from cv_bridge import CvBridge
from numpy import ndarray, dtype
from rclpy.action.server import RCLError

# type: ignore
from rclpy.node import Node

# Import custom message types
# pylint: disable=import-error
# type: ignore
from robotik_interfaces.msg import (
    PuzzlePieceMetadata,
    PlacedPiecesMetadata,
    PlacedPiece,
    Point2DFloat,
)

# type: ignore
from sensor_msgs.msg import CompressedImage

# type: ignore
from std_msgs.msg import Header
from websockets.exceptions import ConnectionClosedOK

import puzzle_solver.piece_placer.placed_piece
from puzzle_solver.model import Puzzle, PuzzlePiece, Point, Edge
from puzzle_solver.ros.ros_util import solve

use_bitmap_image: bool = os.getenv("USE_BITMAP_IMAGE", "False").lower() in ("true", "1", "t")
use_euclidean: bool = os.getenv("USE_EUCLIDEAN", "False").lower() in ("true", "1", "t")
use_linear_placer = os.getenv("PIECE_PLACER", "LINALG").lower() == "linalg"


class MainNode(Node):
    def __init__(self):
        super().__init__("puzzle_solver_main")
        self.get_logger().info("Starting Puzzle Solver main")

        # Publisher for processed puzzle
        self._puzzle_publisher = self.create_publisher(
            PlacedPiecesMetadata, "/solution/placed_pieces", 10
        )

        # Subscribe to piece metadata
        self._metadata_subscription = self.create_subscription(
            PuzzlePieceMetadata, "/digitalization/solution", self._process_image_metadata, 10
        )

        # Subscribe to piece image
        self._image_subscription = self.create_subscription(
            CompressedImage, "/digitalization/original_image", self._process_image, 10
        )

        self._puzzle: Puzzle = Puzzle([])
        self.cv2_bridge = CvBridge()
        self.pending_data: list[tuple[str, ndarray[Any, dtype]]] = []

    def send_solved_puzzle(
        self,
        placed_pieces: dict[str, puzzle_solver.piece_placer.placed_piece.PlacedPiece],
        width: float,
        height: float,
    ):
        self.get_logger().info(str(placed_pieces))
        assert width > 0 and height > 0
        metadata: PlacedPiecesMetadata = PlacedPiecesMetadata()

        header = Header()
        header.stamp = self.get_clock().now().to_msg()
        header.frame_id = "0"
        metadata.header = header

        metadata.width = width
        metadata.height = height

        placed_pieces_metadata: list[PlacedPiece] = []
        for piece_id, placed_piece in placed_pieces.items():
            placed_piece_metadata = PlacedPiece()
            placed_piece_metadata.piece_id = piece_id
            placed_piece_metadata.rotation = placed_piece.angle
            centroid_position = Point2DFloat()
            centroid_position.x = placed_piece.x
            centroid_position.y = placed_piece.y
            placed_piece_metadata.centroid_position = centroid_position
            placed_pieces_metadata.append(placed_piece_metadata)

        metadata.placed_pieces = placed_pieces_metadata

        while True:
            self._puzzle_publisher.publish(metadata)
            self.get_logger().info("Published solution")
            time.sleep(1)

    def _process_image_metadata(self, msg: PuzzlePieceMetadata):
        puzzle_id: str = msg.header.frame_id
        self.get_logger().info(f"Got Metadata: {puzzle_id}")

        if [piece for piece in self._puzzle if piece.id == puzzle_id]:
            if len(self._puzzle) == len(
                [piece for piece in self._puzzle if piece.image_data is not None]
            ):
                self.get_logger().info(
                    "Got duplicate piece id, assuming we got every piece, starting solving"
                )
                self.destroy_subscription(self._image_subscription)
                self.destroy_subscription(self._metadata_subscription)
                self.send_solved_puzzle(
                    *solve(self._puzzle, use_bitmap_image, use_euclidean, use_linear_placer)
                )
            return

        center = Point(msg.geometric_center.x, msg.geometric_center.y)
        vertices = [Point(point.x, point.y) for point in msg.vertices]
        hough_vertices = [Point(point.x, point.y) for point in msg.vertices]
        hough_vertices = [
            hough_vertices[0:2],
            hough_vertices[1:3],
            hough_vertices[2:4],
            [hough_vertices[3], hough_vertices[0]],
        ]
        edges: list[Edge] = [
            Edge(
                [Point(point.point_int.x, point.point_int.y) for point in edge.control_points],
                f"{puzzle_id}_{edge.edge_id}",
                puzzle_id,
                hough_vertice,
            )
            for edge, hough_vertice in zip(msg.edges, hough_vertices)
        ]
        self._puzzle.pieces.append(PuzzlePiece(edges, puzzle_id, vertices, _middle_point=center))
        self._puzzle.pieces[-1].rotate_point_lists()

    def _process_image(self, msg: CompressedImage):
        if self.pending_data:
            matching_pieces = [
                piece for piece in self._puzzle if piece.id == self.pending_data[0][0]
            ]
            if matching_pieces:
                matching_pieces[0].image_data = self.pending_data[0][1]
                self.pending_data.pop(0)
                self._process_image(msg)
                return

        puzzle_id: str = msg.header.frame_id
        self.get_logger().info(f"Got Puzzle Image: {puzzle_id}")

        img = self.cv2_bridge.compressed_imgmsg_to_cv2(msg)

        matching_pieces = [piece for piece in self._puzzle if piece.id == puzzle_id]
        if matching_pieces:
            matching_pieces[0].image_data = img
        else:
            self.pending_data.append((puzzle_id, img))


def main() -> None:
    rclpy.init()
    node = MainNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Puzzle Solver Main interrupted")
    except ConnectionClosedOK:
        node.get_logger().info("Connection closed by client")
    finally:
        node.destroy_node()
        node.get_logger().info("Puzzle Solver Main closed")
        try:
            rclpy.shutdown()
        except RCLError:
            pass


if __name__ == "__main__":
    main()
