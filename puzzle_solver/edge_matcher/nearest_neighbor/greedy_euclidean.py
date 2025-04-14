import math
from typing import Dict, List, Optional, Tuple
from puzzle_solver.model import Edge, Puzzle
from ..edge_matcher import EdgeMatcher
from ...edge_matcher.edge_match_matrix import EdgeMatchMatrix


class NearestEdgeMatcher(EdgeMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle = puzzle
        self.similarity_scores = self._precompute_similarity_scores()
        
    def _precompute_similarity_scores(self) -> Dict[str, Dict[str, float]]:
        edges = self.puzzle.get_edges()
        scores = {edge.id: {} for edge in edges}
        
        for i, edge1 in enumerate(edges):
            for edge2 in edges[i:]:
                if edge1.id != edge2.id:
                    score = self._calculate_similarity(edge1, edge2)
                    scores[edge1.id][edge2.id] = score
                    scores[edge2.id][edge1.id] = score
        
        return scores

    def _calculate_similarity(self, edge1: Edge, edge2: Edge) -> float:
        # copies
        e1 = Edge(edge1.get_points().copy(), edge1.id)
        e2 = Edge(edge2.get_points().copy(), edge2.id)
        
        # align along x-axis starting at origin
        e1.normalize()
        e2.normalize()
        
        # invert one edge for matching
        e2.invert_y()
        
        # Calculate point-wise distances
        total_distance = 0.0
        point_count = min(len(e1.points), len(e2.points))
        
        for i in range(point_count):
            p1 = e1.points[i]
            p2 = e2.points[i]
            distance = math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)
            total_distance += distance
        
        avg_distance = total_distance / point_count
        
        # Convert distance to similarity score
        # scaling factor 5 determines how quickly the score drops with distance
        similarity = math.exp(-5.0 * avg_distance)
        
        return similarity

    def match(self, edge1: Edge, edge2: Edge) -> float:
        # Skip self-comparison
        # 1 = perfect match, 0 = no match
        if edge1.id == edge2.id:
            return 0.0
            
        # Look up the score
        return self.similarity_scores[edge1.id].get(edge2.id, 0.0)
    
    def get_best_match(self, edge: Edge, candidates: Optional[List[Edge]] = None) -> Tuple[Optional[Edge], float]:
        if candidates is None:
            candidates = self.puzzle.get_edges()
            
        best_score = 0.0
        best_match = None
        
        # Filter out self from candidates if present
        candidates = [c for c in candidates if c.id != edge.id]
        
        for candidate in candidates:
            score = self.match(edge, candidate)
            if score > best_score:
                best_score = score
                best_match = candidate
                
        return best_match, best_score
    
    # def build_match_matrix(self) -> EdgeMatchMatrix:
    #     edges = self.puzzle.get_edges()
    #     matrix = []
        
    #     for edge1 in edges:
    #         row = []
    #         for edge2 in edges:
    #             row.append(self.match(edge1, edge2))
    #         matrix.append(row)
                
    #     return matrix