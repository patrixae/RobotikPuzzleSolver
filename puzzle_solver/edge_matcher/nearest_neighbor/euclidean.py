import time
import numpy as np

def read_fvecs(fp):
    a = np.fromfile(fp, dtype='int32')
    d = a[0]
    return a.reshape(-1, d + 1)[:, 1:].copy().view('float32')

class euclidean():
    def __init__(self, xb):
        # Load the base vectors
        self.xb = read_fvecs('puzzle_solver/edge_matcher/nearest_neighbor/sift/sift_base.fvecs')
        self.dim = self.xb.shape[1]  # Should be 128 for SIFT
        print(f"Loaded {len(self.xb)} vectors with {self.dim} dimensions")
    
    def find_nearest_neighbor(self, query_vector, k=1):
        # Calculate the squared Euclidean distance
        distances = np.linalg.norm(self.xb - query_vector, axis=1)
        
        # Get the indices of the k nearest neighbors
        nearest_indices = np.argsort(distances)[:k]
        
        # Return the k nearest neighbors and their distances
        return nearest_indices, distances[nearest_indices]
    
    def batch_find_nearest_neighbour(self, query_vectors, k=1):
        results = []
        start_time = time.time()

        for i, query in enumerate(query_vectors):
            indices, distances = self.find_nearest_neighbor(query, k)
            results.append((indices, distances))
            if i % 100 == 0:
                elapsed = time.time() - start_time
                print(f"Processed {i + 1}/{len(query_vectors)} queries in {elapsed:.2f}s")

        total_time = time.time() - start_time
        print(f"Total time for {len(query_vectors)} queries: {total_time:.2f}s")    
        return results