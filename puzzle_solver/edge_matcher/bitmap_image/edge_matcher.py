import math
import cv2
import numpy as np
from typing import Tuple

import matplotlib.pyplot as plot
from matplotlib import pyplot as plt

from puzzle_solver.edge_matcher import EdgeMatcher
from puzzle_solver.model import Edge
from puzzle_solver.model import Point
from puzzle_solver.model import PuzzlePiece
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.file_parser import get_puzzle as get_parsed_puzzle


class ImageBitmapEdgeMatcher(EdgeMatcher):
    def match(self, edge1: Edge, edge2: Edge) -> float:
        """
        Vergleicht zwei Kanten und gibt einen Ähnlichkeitswert zwischen 0.0 (unpassend) und 1.0 (perfekt passend) zurück.
        """

        # Schritt 0: Prüfen. ob gleichartige Kanten verglichen werden sollen -> können nicht matchen uns sind automatisch 0
        if edge1.type == EdgeType.OUTER or edge2.type == EdgeType.OUTER or \
                (edge1.type == EdgeType.MALE and edge2.type == EdgeType.MALE) or \
                (edge1.type == EdgeType.FEMALE and edge2.type == EdgeType.FEMALE):
            return 0.0

        # Schritt 1: Puzzleteil in Binärmaske umwandeln
        mask1: np.ndarray = self.to_binary_mask(edge1)
        mask2: np.ndarray = self.to_binary_mask(edge2)

        # Schritt 2: Fenster über Kanten richtig ausschneiden
        length1: float = edge1.get_edge_length()
        length2: float = edge2.get_edge_length()
        window_width: int = int(max(length1, length2))

        # Bestimme jeweils die erforderliche Fensterhöhe
        height1: float = self.determine_window_height(edge1)
        height2: float = self.determine_window_height(edge2)
        window_height: int = int(max(height1, height2))

        extracted_mask1, start1, end1 = self.extract_edge_window_from_mask(mask1, edge1, window_width,
                                                                           window_height)
        self._save_mask(extracted_mask1,edge1, "C2C")
        extracted_mask2, start2, end2 = self.extract_edge_window_from_mask(mask2, edge2, window_width,
                                                                           window_height)
        self._save_mask(extracted_mask2, edge2, "C2C")
        # Schritt 3: Die Außgeschnittenen Fenster normalisieren
        normalized_mask1: np.ndarray = self.normalize_edge_window(extracted_mask1, start1, end1)
        normalized_mask2: np.ndarray = self.normalize_edge_window(extracted_mask2, start2, end2)

        # Schritt 4: Kanten aneinander legen
        xor_result = cv2.bitwise_xor(normalized_mask1, normalized_mask2)

        # Schritt 5: Es wird ein kleineres Fenster in der Mitte des XOR Vergleichs ausgeschnitten
        cropped_xor_result: np.ndarray = self.crop_center_window(xor_result)

        # Schritt 6: Score berechnen
        total_pixels = cropped_xor_result.size
        mismatched_pixels = np.count_nonzero(cropped_xor_result)

        score = 1.0 - (mismatched_pixels / total_pixels)

        return score

    def _save_mask(self, mask, edge, type):
        #Todo: delete. only for debugging
        plt.imshow(mask, cmap='gray')
        plt.title("Binary Mask")
        plt.axis('off')  # Optional: Achsen ausblenden
        plt.savefig(f"{edge.id}_{type}.jpg")

    @staticmethod
    def to_binary_mask(edge: Edge) -> np.ndarray:
        """
        Erstellt eine Binärmaske aus dem Puzzlestückbild, zu dem die gegebene Kante gehört.
        Schwarzer oder transparenter Hintergrund wird entfernt, das Puzzlestück bleibt übrig.
        Die Maske hat die gleiche Größe wie das Originalbild.

        Args:
            edge (Edge): Eine Kante des Puzzlestücks (enthält Referenz zum zugehörigen PuzzlePiece)

        Returns:
            np.ndarray: Binärmaske (dtype=uint8, Werte: 0 = Hintergrund, 255 = Puzzlestück)
        """
        # Bildpfad über das PuzzlePiece-Objekt abrufen
        image_path = edge.puzzle_piece.image_path

        #Todo: Only Debugging. Delete! Also, if this approach works, just read in the image while instantiating the Edge object and ditch this code.
        image_path = f"../../../sample_data/sample_01/images/{image_path.split("/")[-1]}"

        # Bild laden (mit Alpha-Kanal, falls vorhanden)
        img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)

        if img is None:
            raise ValueError(f"Bild konnte nicht geladen werden: {image_path}")

        # Prüfen, ob ein Alpha-Kanal vorhanden ist
        if img.shape[2] == 4:
            # Transparenzmaske extrahieren
            alpha = img[:, :, 3]
            # Alles was sichtbar ist, soll weiß werden
            mask = np.where(alpha > 0, 255, 0).astype(np.uint8)
        else:
            # Kein Alpha vorhanden – prüfen, ob Hintergrund schwarz ist
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            _, mask = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)

        return mask

    @staticmethod
    def extract_edge_window_from_mask(mask: np.ndarray, edge: Edge, window_width: int, window_height: int) -> \
            Tuple[np.ndarray, Point, Point]:
        # Eckpunkte der Kante bestimmen
        try:
            p1, p2 = edge.get_edge_vertices()
        except Exception as e:
            raise ValueError(f"Konnte Eckpunkte für Edge nicht bestimmen: {e}")

        pt1 = np.array([p1.x, p1.y], dtype=np.float32)
        pt2 = np.array([p2.x, p2.y], dtype=np.float32)

        edge_vector = pt2 - pt1
        edge_length = np.linalg.norm(edge_vector)
        if edge_length == 0:
            raise ValueError("Kante hat keine Länge!")

        direction_unit = edge_vector / edge_length
        normal_unit = np.array([-direction_unit[1], direction_unit[0]])

        pt1_scaled = pt1
        pt2_scaled = pt1 + direction_unit * window_width

        output_size = (int(window_width), int(window_height))

        dst_quad = np.array([
            [0, 0],
            [output_size[0] - 1, 0],
            [output_size[0] - 1, output_size[1] - 1],
            [0, output_size[1] - 1]
        ], dtype=np.float32)

        src_quad = np.array([
            pt1_scaled - normal_unit * (window_height // 2),
            pt2_scaled - normal_unit * (window_height // 2),
            pt2_scaled + normal_unit * (window_height // 2),
            pt1_scaled + normal_unit * (window_height // 2)
        ], dtype=np.float32)

        M = cv2.getPerspectiveTransform(src_quad, dst_quad)

        warped = cv2.warpPerspective(mask, M, output_size, flags=cv2.INTER_NEAREST)

        # Transformierte Start- und Endpunkte berechnen
        start_transformed = cv2.perspectiveTransform(np.array([[pt1]], dtype=np.float32), M)[0][0]
        end_transformed = cv2.perspectiveTransform(np.array([[pt2_scaled]], dtype=np.float32), M)[0][0]

        start_point = Point(float(start_transformed[0]), float(start_transformed[1]))
        end_point = Point(float(end_transformed[0]), float(end_transformed[1]))

        return warped, start_point, end_point

    @staticmethod
    def normalize_edge_window(mask: np.ndarray, start: Point, end: Point) -> np.ndarray:
        """
        Dreht das Fensterbild so, dass die Kante waagrecht (horizontal) ausgerichtet ist.
        Die Rotation erfolgt um den Startpunkt, und dieser wird anschließend auf (0, 0) verschoben.
        """

        # Winkel zwischen Start- und Endpunkt berechnen (in Grad)
        angle = np.degrees(start.get_angle(end))

        # Rotationsmatrix um den Startpunkt
        rot_mat = cv2.getRotationMatrix2D((start.x, start.y), -angle, 1.0)

        # Bildgröße beibehalten
        rotated = cv2.warpAffine(mask, rot_mat, (mask.shape[1], mask.shape[0]),
                                 flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))

        # Startpunkt nach der Rotation bestimmen
        rotated_start = np.dot(rot_mat, np.array([start.x, start.y, 1]))

        # Verschiebung berechnen, um Startpunkt auf (0, 0) zu setzen
        tx, ty = -rotated_start[0], -rotated_start[1]
        translation_mat = np.array([[1, 0, tx], [0, 1, ty]], dtype=np.float32)

        # Verschieben
        translated = cv2.warpAffine(rotated, translation_mat, (mask.shape[1], mask.shape[0]),
                                    flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))

        return translated

    @staticmethod
    def crop_center_window(mask: np.ndarray, width_ratio: float = 0.6, height_ratio: float = 0.8) -> np.ndarray:
        """
        Schneidet ein zentrales Fenster aus dem gegebenen Bild aus, um die Randbereiche zu ignorieren.
        Das Fenster wird relativ zur Originalgröße bestimmt.

        Args:
            mask (np.ndarray): Das Eingabebild (z.B. das XOR-Ergebnis).
            width_ratio (float): Anteil der Breite des zentralen Fensters (z.B. 0.6 = 60%).
            height_ratio (float): Anteil der Höhe des zentralen Fensters (z.B. 0.8 = 80%).

        Returns:
            np.ndarray: Das ausgeschnittene zentrale Fenster.
        """
        h, w = mask.shape[:2]

        crop_w = int(w * width_ratio)
        crop_h = int(h * height_ratio)

        start_x = (w - crop_w) // 2
        start_y = (h - crop_h) // 2

        cropped = mask[start_y:start_y + crop_h, start_x:start_x + crop_w]

        return cropped

    @staticmethod
    def determine_window_height(edge: Edge) -> float:
        """
        Bestimmt die erforderliche Höhe des Fensters (in Pixeln), um die gesamte Wölbung der Kante zu erfassen.
        Dabei wird die Kante entlang ihrer Verbindungsachse ausgerichtet, um die maximale Abweichung in y-Richtung zu messen.
        """

        # Kopiere Punkte, damit Original nicht verändert wird
        aligned_points = [Point(p.x, p.y) for p in edge.get_points()]

        # Start- und Endpunkt bestimmen
        start, end = aligned_points[0], aligned_points[-1]

        # Drehwinkel bestimmen
        dx, dy = end.x - start.x, end.y - start.y
        angle = math.atan2(dy, dx)

        # Drehe Punkte, sodass Start-End-Achse horizontal liegt (entlang x-Achse)
        for p in aligned_points:
            p.rotate_point(start, -angle)

        # Ermittle maximale y-Abweichung
        y_values = [abs(p.y - start.y) for p in aligned_points]
        max_y = max(y_values)

        # Sicherheitsrand hinzufügen (optional)
        padding = 5.0

        return max_y * 2 + padding  # doppelt, da oben und unten

    def straight_edge(self) -> Edge:
        raise NotImplementedError


if __name__ == '__main__':
    path_to_puzzle_json = "../../../sample_data/sample_01/data.json"
    parsed_puzzle = get_parsed_puzzle(path_to_puzzle_json)
    btm = ImageBitmapEdgeMatcher()
    all_edges = parsed_puzzle.get_edges()
    btm.match(edge1=all_edges[0], edge2=all_edges[2])
