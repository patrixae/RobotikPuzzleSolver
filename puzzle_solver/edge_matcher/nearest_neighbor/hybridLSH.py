# type: ignore
import time
import sys

sys.path.append("c:/Users/lamba/Documents/SMT 3/Robotik/loesung/")
import numpy as np
from puzzle_solver.edge_matcher.nearest_neighbor.lsh import Lsh, read_fvecs
from puzzle_solver.edge_matcher.nearest_neighbor.euclidean import euclidean


class hybridLSH(Lsh):
    """
    Extends LSH class to add exact distance refinement within buckets with Euclidean Distance.
    """

    def __init__(
        self, base_path="puzzle_solver/edge_matcher/nearest_neighbor/sift/sift_base.fvecs", k=24
    ):
        # Load base vectors
        self.xb = read_fvecs(base_path)
        d = self.xb.shape[1]

        self.hyperplane_norms = np.random.rand(k, d) - 0.5
        self.buckets = {}

        # Process all base vectors
        for i, v in enumerate(self.xb):
            v_dot = np.dot(v, self.hyperplane_norms.T)
            v_dot = v_dot > 0
            v_dot = v_dot.astype(int)
            hash_str = "".join(v_dot.astype(str))

            if hash_str not in self.buckets:
                self.buckets[hash_str] = []
            self.buckets[hash_str].append(i)

        print(
            f"\nHybrid LSH initialized with {len(self.xb)} vectors in {len(self.buckets)} buckets"
        )

    def find_nearest_neighbor(self, query_vector, fallback_to_exact=False):
        hash_str = self.compute_hash(query_vector)
        if hash_str in self.buckets:
            bucket_indices = self.buckets[hash_str]

            # Find nearest vector in the bucket
            min_dist = float("inf")
            nearest_index = None

            for index in bucket_indices:
                dist = np.linalg.norm(query_vector - self.xb[index])
                if dist < min_dist:
                    min_dist = dist
                    nearest_index = index

            return nearest_index, min_dist

        elif fallback_to_exact:
            # If bucket is empty, fallback to euclcidean search
            distances = np.linalg.norm(self.xb - query_vector, axis=1)
            nearest_index = np.argmin(distances)
            return nearest_index, distances[nearest_index]
        else:
            # If no bucket found, return None
            return None


if __name__ == "__main__":
    base_path = "puzzle_solver/edge_matcher/nearest_neighbor/sift/sift_base.fvecs"
    query_path = "puzzle_solver/edge_matcher/nearest_neighbor/sift/sift_query.fvecs"

    xq = read_fvecs(query_path)
    print(f"Loaded {len(xq)} query vectors")

    euclidean_search = euclidean(base_path)
    lsh = Lsh()

    num_test_queries = 10
    print("\nComparing LSH vs Euclidean search")
    for i in range(num_test_queries):
        query = xq[i]

        # LSH Time
        lsh_start = time.time()
        lsh_matches = lsh.match(query)
        lsh_time = time.time() - lsh_start
        # Euclidean Time
        euclidean_start = time.time()
        euclidean_idx, euclidean_dist = euclidean_search.find_nearest_neighbor(query)
        euclidean_time = time.time() - euclidean_start

        # Convert numpy values to Python scalar types for formatting
        if isinstance(euclidean_idx, np.ndarray):
            euclidean_idx = euclidean_idx.item()
        if isinstance(euclidean_dist, np.ndarray):
            euclidean_dist = euclidean_dist.item()

        print(f"\nQuery {i}:")
        print(f"  LSH found {lsh_matches} matches in {lsh_time:.6f}s")
        print(
            f"  Exact search found nearest at index {euclidean_idx} with distance {euclidean_dist:.4f} in {euclidean_time:.6f}s"
        )
        print(f"  Speed ratio: {euclidean_time/lsh_time:.2f}x")

    # Hybrid LSH
    hybrid_lsh = hybridLSH()
    print("\nTesting Hybrid LSH = LSH + Euclidean")
    for i in range(num_test_queries):
        query = xq[i]

        hybrid_start = time.time()
        result = hybrid_lsh.find_nearest_neighbor(query)
        hybrid_time = time.time() - hybrid_start

        if result:
            nearest_index, dist = result
            print(
                f"Query {i}: Found nearest index {nearest_index} with distance {dist:.4f} in {hybrid_time:.6f}s"
            )
        else:
            print(f"Query {i}: NO match found in bucket")
