# type: ignore
import rclpy

# type: ignore
from rclpy.node import Node
from websockets.exceptions import ConnectionClosedOK


class MainNode(Node):
    def __init__(self):
        super().__init__("puzzle_solver_main")
        self.get_logger().info("Starting Puzzle Solver main")

        # TODO: add digitalisation listener

        # puzzle = (
        #     test_data.get_puzzle() if
        #     args.mock else
        #     file_parser.get_puzzle(args.DATA) # type: ignore
        # )
        #
        # edge_matcher = CompositeEdgeMatcher(args.edge_matcher, puzzle)
        # piece_matcher = PieceMatcherImpl(edge_matcher)
        # BottomUpSolver(piece_matcher, puzzle, Edge([], "straight"))

        # TODO: add visualisation publisher


def main() -> None:
    rclpy.init()
    node = MainNode()
    try:
        # rclpy.spin(node)
        pass
    except KeyboardInterrupt:
        node.get_logger().info("Puzzle Solver Main interrupted")
    except ConnectionClosedOK:
        node.get_logger().info("Connection closed by client")
    finally:
        node.destroy_node()
        node.get_logger().info("Puzzle Solver Main closed")


if __name__ == "__main__":
    main()
