# type: ignore
from turtle import Shape
from typing import Any
import numpy as np


# now define a function to read the fvecs file format of Sift1M dataset
def read_fvecs(fp: str) -> np.ndarray[Shape, np.dtype[Any]]:
    a = np.fromfile(fp, dtype="int32")
    d = a[0]
    return a.reshape(-1, d + 1)[:, 1:].copy().view("float32")


class Lsh:
    def __init__(self):
        xb = read_fvecs(
            "puzzle_solver/edge_matcher/nearest_neighbor/sift/sift_base.fvecs"
        )  # Save as

        k = 24
        d = 128

        self.hyperplane_norms = np.random.rand(k, d) - 0.5
        self.vectors = []
        self.buckets = {}

        for v in xb:
            v_dot = np.dot(v, self.hyperplane_norms.T)
            v_dot = v_dot > 0
            v_dot = v_dot.astype(int)
            self.vectors.append(v_dot)
        i = 0
        for i in range(len(self.vectors)):
            hash_str = "".join(self.vectors[i].astype(str))
            if hash_str not in self.buckets.keys():
                self.buckets[hash_str] = []
            self.buckets[hash_str].append(i)

    def compute_hash(self, v):
        v_dot = np.dot(v, self.hyperplane_norms.T)
        v_dot = v_dot > 0
        v_dot = v_dot.astype(int)
        hash_str = "".join(v_dot.astype(str))
        return hash_str

    def match(self, v):
        hash_str = self.compute_hash(v)
        if hash_str not in self.buckets.keys():
            return 0
        return len(self.buckets[hash_str])

    def find_nearest_bucket_distance(self, v):
        # Get the hash of the input vector
        target_hash = self.compute_hash(v)

        # If this is the only vector in its bucket, find nearest bucket
        if target_hash in self.buckets:
            return None  # Not a single-vector bucket

        min_distance = float("inf")

        # Compare with all other hashes
        for hash_str in self.buckets:
            if hash_str == target_hash:
                continue  # skip itself

            # Calculate Hamming distance
            distance = sum(c1 != c2 for c1, c2 in zip(target_hash, hash_str))

            if distance < min_distance:
                min_distance = distance

        return min_distance if min_distance != float("inf") else None


if __name__ == "__main__":
    xq = read_fvecs("puzzle_solver/edge_matcher/nearest_neighbor/sift/sift_query.fvecs")
    lsh = Lsh()
    for i, vq in enumerate(xq):
        matches = lsh.match(vq)
        print(f"for vec {i}: found {matches} matches")
        # if matches == 0:  # Found a bucket with no match
        #     distance = lsh.find_nearest_bucket_distance(vq)
        #     print(f'Vector {i} is alone in its bucket. Nearest bucket Hamming distance: {distance}')
