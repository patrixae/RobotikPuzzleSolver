import pathlib
from typing import Dict

import numpy as np
from PIL import Image


# Todo: Needs to be deleted after approach is clear.
def load_image_files():
    tryout_file_path = pathlib.Path('../../resources/bitmap_tryouts/')  # Todo: Prettify filepath.
    filenames = [tryout_file_path / f.name for f in tryout_file_path.iterdir() if f.is_file()]
    return filenames


def convert_image_to_matrix(image: Image, ):
    # Later in development this step will not be necessary anymore and deleted.
    # This is just for experimental purposes.
    width, height = image.size
    matrix = np.zeros((height, width))
    for y in range(height):  # Each pixel has coordinates
        for x in range(width):
            SRGB = image.getpixel((x, y))
            S, R, G, B = SRGB  # Extract RGB values
            if B == 255:
                # print(y, x)
                matrix[y, x] = 1
    return matrix


def images_as_matrices() -> Dict[int, np.array]:
    bitmaps: Dict[int, np.array] = {}
    for identifier, file_path in enumerate(load_image_files()):
        image = Image.open(file_path, "r")
        bitmap = convert_image_to_matrix(image=image)
        bitmaps[identifier] = bitmap
    return bitmaps


def add_matrices(try_to_fit, fitting_matrix):
    """
    # Wenn die Matrizen nicht gleich lang oder gleich breit sind dann können wir die ausschließen. --> Sollte aber nach der normalisierung nicht passieren.
    # Wir können einen %-Wert ausrechnen zu wie viel % sich die Kanten überschneiden.
    # Anzahl der Punkte einer Kante. Dann die anderen Kanten aufaddieren und 2er zählen.
    # 2er-Anzahl durch die Anzahl der ursprungs-1er teilen * 100 für einen primitiven Fitting Score in %.
    """
    origin_unique_values, origin_counts = np.unique(try_to_fit, return_counts=True)
    origin_occurences = dict(zip(origin_unique_values, origin_counts))
    result = try_to_fit + fitting_matrix
    unique_values, counts = np.unique(result, return_counts=True)
    occurences = dict(zip(unique_values, counts))
    twos_count = 0
    if 2 in occurences:
        twos_count = occurences[2]
    score = twos_count / origin_occurences[1]
    return score


if __name__ == '__main__':
    bitmaps = images_as_matrices()
    current_id = 0
    try_to_fit = bitmaps[current_id]
    for bitmap_id in bitmaps.keys():
        if bitmap_id == current_id:
            continue
        score = add_matrices(try_to_fit, bitmaps[bitmap_id])
        print(score)
