import numpy as np
from puzzle_solver.model import Edge, Puzzle
from ..edge_matcher import EdgeMatcher


class NearestEdgeMatcher(EdgeMatcher):

    def __init__(self, puzzle: Puzzle):
        k = 24
        self.edges = puzzle.get_edges()
        d = len(self.edges[0].get_points()) +1
        self.hyperplane_norms = np.random.rand(k, d) - 0.5
        self.buckets = {}
        # self.bucketsMonk = {}
        # self.bucketsNun = {}
        for i, edge in enumerate(self.edges):
            # add length of edge as additional dimension
            hash_str = self.compute_hash(edge)
            
            if hash_str not in self.buckets:
                self.buckets[hash_str] = []
            self.buckets[hash_str].append(i)

            # if edge.isMonk() :
            #     if hash_str not in self.bucketsMonk:
            #         self.bucketsMonk[hash_str] = []
            #     self.bucketsMonk[hash_str].append(i)
            # else:
            #     if hash_str not in self.bucketsNun:
            #         self.bucketsNun[hash_str] = []
            #     self.bucketsNun[hash_str].append(i)

    def compute_hash(self, edge: Edge):
        points = edge.get_points()
        edge_len = points[len(points) - 1].get_length_to(points[0])
        v = [point.y for point in points]
        v.append(edge_len)
        v_dot = np.dot(v, self.hyperplane_norms.T)
        v_dot = v_dot > 0
        v_dot = v_dot.astype(int)
        hash_str = ''.join(v_dot.astype(str))
        return hash_str
    
    def euclidean_distance_to_edge(self, edge: Edge):
        v1 = [point.y for point in edge.get_points()]
        def euclidean_distance(index: int):
            v2 = np.array([point.y for point in self.edges[index].get_points()])
            return np.linalg.norm(v1 - v2)
        return euclidean_distance

    def find_nearest_neighbours(self, edge: Edge, buckets: dict) -> list[Edge]:
        hash_str = self.compute_hash(edge)
        if hash_str in buckets:
            bucket_indices: list[int] = buckets[hash_str]

            # sort matching bucket by euclidean distance
            bucket_indices.sort(key=self.euclidean_distance_to_edge(edge))

            return [self.edges[index] for index in bucket_indices]
        
        elif False:
            # If bucket is empty, fallback to hamming distance plus euclidean search
            pass
        else:
            # If no bucket found, return None
            return None
    def match(self, edge: Edge) -> Edge:
        buckets = self.buckets
        # if edge.isMonk():
        #     buckets = self.bucketsNun
        # else:
        #     buckets = self.bucketsMonk

        return self.find_nearest_neighbours(edge, buckets)[0]
